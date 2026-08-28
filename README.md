# AWS Serverless News Pipeline

A **fully serverless news pipeline on AWS**, provisioned end-to-end with Terraform.
A request hits an API, a Lambda fetches live news for a topic, stores it, and returns
it as JSON — with the API key kept out of the code entirely. Solo project (MSc Cloud
Computing capstone), built and iterated over several phases.

## What it does

Client → API Gateway → Lambda → NewsAPI
├── Secrets Manager (API key fetched at runtime)
└── DynamoDB (articles persisted, deduplicated)
Static dashboard (S3 + CORS) · Streamlit app

Call the endpoint with `?topic=...`, and the Lambda pulls the NewsAPI key from
**Secrets Manager at runtime**, fetches the latest articles, stores them in
**DynamoDB** (keyed on topic + url, so re-fetching overwrites rather than duplicates),
and returns clean JSON. A static dashboard (S3-hosted, CORS-enabled) and a Streamlit
app sit on top.

## Why it's built this way
- **Secrets Manager, never hardcoded** — the API key lives only in Secrets Manager and
  is read at request time; it never touches the repo or the code.
- **Standard library + boto3 only** — no dependency packaging needed for the Lambda.
- **Real error handling** — distinct responses for upstream timeout (504) vs. internal
  errors (500), with the topic echoed back for debuggability.
- **Idempotent storage** — topic + url as the DynamoDB key means no duplicate rows.
- **Infrastructure as code** — the whole stack (`main.tf`, `variables.tf`, `outputs.tf`,
  `website.tf`) stands up or tears down with one Terraform command.

## Stack
Terraform (HCL) · AWS Lambda · API Gateway · Secrets Manager · DynamoDB · S3 (static site + CORS) · Python (stdlib + boto3) · Streamlit

## Structure

lambda_src/ → Lambda handler (fetch → transform → store → return)
site/ → static S3-hosted dashboard
streamlit-app/ → Streamlit front-end
main.tf, variables.tf, outputs.tf, website.tf → Terraform infrastructure


## Run it
1. Store your NewsAPI key in AWS Secrets Manager under the name in `variables.tf` (`capstone-newsapi-key`).
2. `terraform init` → `terraform apply`
3. Call the API Gateway endpoint Terraform outputs (optionally `?topic=...`).
4. `terraform destroy` to tear everything down.

*API keys are never stored in this repo — they live in Secrets Manager and are read at runtime.*

To use it: repo → README.md → pencil (edit) → select all → replace → Commit.
