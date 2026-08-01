output "website_url" {
  description = "Public S3 website URL for the dashboard."
  value       = "http://${aws_s3_bucket_website_configuration.site.website_endpoint}"
}

output "api_url" {
  description = "Public endpoint. Open this + /news in a browser."
  value       = "${aws_apigatewayv2_api.http_api.api_endpoint}/news"
}

output "lambda_role_arn" {
  description = "Confirms the function runs under LabRole."
  value       = aws_lambda_function.app.role
}

output "dynamodb_table" {
  description = "Table where articles are stored."
  value       = aws_dynamodb_table.articles.name
}

output "secret_name" {
  description = "Secret to set out of band before calling the URL."
  value       = aws_secretsmanager_secret.newsapi_key.name
}
