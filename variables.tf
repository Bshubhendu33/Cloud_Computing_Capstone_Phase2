variable "site_bucket_name" {
  description = "Globally unique S3 bucket name for the website. Change if taken."
  type        = string
  default     = "capstone-news-dashboard-shubh-2026"
}

variable "function_name" {
  description = "Name of the Lambda function."
  type        = string
  default     = "capstone-news"
}

variable "secret_name" {
  description = "Name of the Secrets Manager secret holding the NewsAPI key."
  type        = string
  default     = "capstone-newsapi-key"
}

variable "table_name" {
  description = "Name of the DynamoDB table storing articles."
  type        = string
  default     = "capstone-articles"
}

variable "default_topic" {
  description = "Topic fetched when no ?topic= is supplied."
  type        = string
  default     = "technology"
}

