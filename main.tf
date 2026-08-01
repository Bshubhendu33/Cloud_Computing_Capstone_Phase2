# ===========================================================================
# Capstone - News Sentiment Pipeline (defended build)
# Region: us-east-1 (AWS Academy Learner Lab)
#
# FOUR AWS services, each doing real work:
#   1. AWS Lambda        - runs the handler
#   2. Amazon API Gateway - public HTTPS front door
#   3. AWS Secrets Manager - holds the NewsAPI key, read at runtime
#   4. Amazon DynamoDB    - persists every article the pipeline fetches
#
# Everything is provisioned as Terraform. The Lambda runs under the existing
# LabRole (referenced, never created - the lab denies iam:CreateRole).
# ===========================================================================

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# --- Reference the existing LabRole (data source, not created) -------------
data "aws_iam_role" "lab_role" {
  name = "LabRole"
}

# --- Service 3: Secrets Manager (container only; value set out of band) -----
resource "aws_secretsmanager_secret" "newsapi_key" {
  name        = var.secret_name
  description = "NewsAPI key. Value set out of band via CLI, never in code."
}

# --- Service 4: DynamoDB - stores each fetched article ----------------------
# On-demand billing = no idle cost. Partition key = topic, sort key = url,
# so re-fetching the same article for a topic overwrites rather than dupes.
resource "aws_dynamodb_table" "articles" {
  name         = var.table_name
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "topic"
  range_key    = "url"

  attribute {
    name = "topic"
    type = "S"
  }
  attribute {
    name = "url"
    type = "S"
  }
}

# --- Package the handler from source ---------------------------------------
data "archive_file" "lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/lambda_src"
  output_path = "${path.module}/build/lambda.zip"
}

# --- Service 1: Lambda ------------------------------------------------------
resource "aws_lambda_function" "app" {
  function_name    = var.function_name
  role             = data.aws_iam_role.lab_role.arn
  handler          = "handler.lambda_handler"
  runtime          = "python3.12"
  timeout          = 20
  filename         = data.archive_file.lambda_zip.output_path
  source_code_hash = data.archive_file.lambda_zip.output_base64sha256

  environment {
    variables = {
      SECRET_NAME   = aws_secretsmanager_secret.newsapi_key.name
      TABLE_NAME    = aws_dynamodb_table.articles.name
      DEFAULT_TOPIC = var.default_topic
    }
  }
}

# --- Service 2: API Gateway (HTTP API) - the public front door -------------
resource "aws_apigatewayv2_api" "http_api" {
  name          = "${var.function_name}-api"
  protocol_type = "HTTP"

  cors_configuration {
    allow_origins = ["*"]
    allow_methods = ["GET"]
    allow_headers = ["*"]
  }
}

resource "aws_apigatewayv2_integration" "lambda_integration" {
  api_id                 = aws_apigatewayv2_api.http_api.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.app.invoke_arn
  integration_method     = "POST"
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "news_route" {
  api_id    = aws_apigatewayv2_api.http_api.id
  route_key = "GET /news"
  target    = "integrations/${aws_apigatewayv2_integration.lambda_integration.id}"
}

resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.http_api.id
  name        = "$default"
  auto_deploy = true
}

resource "aws_lambda_permission" "allow_apigw" {
  statement_id  = "AllowInvokeFromHttpApi"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.app.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.http_api.execution_arn}/*/*"
}
