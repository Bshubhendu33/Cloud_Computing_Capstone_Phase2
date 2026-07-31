# News Sentiment Pipeline - Streamlit Dashboard

A visual front-end for the capstone API. It calls the live /news endpoint and
shows the articles as cards. This runs as a CLIENT of the AWS service - it is
not part of the AWS deployment (that's the point of separation to explain in
the defense).

## Run it locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
A browser tab opens at http://localhost:8501.

## Use it
1. In the sidebar, paste your API URL (from `terraform output api_url`).
   It ends with /news.
2. Type a topic (bitcoin, tesla, ai, ...).
3. Click "Fetch news".

You'll see the article count, the articles as cards, and (in the expander) the
raw JSON your endpoint returned.

## How to describe it in the defense
"The pipeline runs entirely on AWS, provisioned with Terraform - Lambda, API
Gateway, Secrets Manager, DynamoDB. This Streamlit dashboard is a separate
client that calls the public API to visualise the results. It runs locally, so
it's not a fifth AWS service - it's a consumer of the one we built."

## Note
Because Streamlit calls the API server-side (Python), there is no browser CORS
issue - nothing extra needed on the API.
