"""
Capstone handler - News Sentiment Pipeline
------------------------------------------
On each request:
  1. Read the NewsAPI key from Secrets Manager at runtime.
  2. Call NewsAPI once for the requested topic.
  3. Transform each article down to the useful fields.
  4. Store each article in DynamoDB (persist over time).
  5. Return the articles as JSON.

Only the standard library + boto3 are used, so nothing needs packaging.
"""

import json
import os
import urllib.request
import urllib.parse
import urllib.error

import boto3

secrets_client = boto3.client("secretsmanager")
dynamodb = boto3.resource("dynamodb")

SECRET_NAME = os.environ["SECRET_NAME"]
TABLE_NAME = os.environ["TABLE_NAME"]
DEFAULT_TOPIC = os.environ.get("DEFAULT_TOPIC", "technology")

table = dynamodb.Table(TABLE_NAME)


def get_api_key():
    """Read the NewsAPI key from Secrets Manager at runtime."""
    resp = secrets_client.get_secret_value(SecretId=SECRET_NAME)
    return resp["SecretString"]


def lambda_handler(event, context):
    params = (event.get("queryStringParameters") or {}) if isinstance(event, dict) else {}
    topic = (params or {}).get("topic", DEFAULT_TOPIC)

    try:
        api_key = get_api_key()

        # --- One real external API call ------------------------------------
        query = urllib.parse.urlencode({
            "q": topic,
            "pageSize": 5,
            "language": "en",
            "sortBy": "publishedAt",
            "apiKey": api_key,
        })
        url = f"https://newsapi.org/v2/everything?{query}"
        req = urllib.request.Request(url, headers={"User-Agent": "capstone"})
        with urllib.request.urlopen(req, timeout=5) as response:
            raw = json.loads(response.read().decode())

        # --- Transform + store each article --------------------------------
        articles = []
        for a in raw.get("articles", []):
            item = {
                "topic": topic,
                "url": a.get("url") or "unknown",
                "title": a.get("title"),
                "source": (a.get("source") or {}).get("name"),
                "publishedAt": a.get("publishedAt"),
            }
            # Persist to DynamoDB. topic + url is the key, so re-fetching the
            # same article overwrites instead of duplicating.
            table.put_item(Item=item)
            articles.append(item)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "topic": topic,
                "article_count": len(articles),
                "stored_in": TABLE_NAME,
                "articles": articles,
            }),
        }

    except urllib.error.URLError:
        return {
            "statusCode": 504,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "news upstream timeout", "topic": topic}),
        }
    except Exception as exc:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(exc), "topic": topic}),
        }
