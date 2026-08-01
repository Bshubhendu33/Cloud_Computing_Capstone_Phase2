# ===========================================================================
# S3 static website - the public dashboard front-end (service 5)
# A plain HTML/JS page hosted on S3 that calls our /news API and shows cards.
# Everything stays on AWS, all provisioned as Terraform.
# ===========================================================================

# The bucket that holds the website files. Names are globally unique.
resource "aws_s3_bucket" "site" {
  bucket = var.site_bucket_name
}

# Turn the bucket into a website (serves index.html).
resource "aws_s3_bucket_website_configuration" "site" {
  bucket = aws_s3_bucket.site.id
  index_document {
    suffix = "index.html"
  }
}

# Allow public read access (a public website needs this).
resource "aws_s3_bucket_public_access_block" "site" {
  bucket                  = aws_s3_bucket.site.id
  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# Bucket policy: anyone can read the objects (it's a public website).
resource "aws_s3_bucket_policy" "site" {
  bucket     = aws_s3_bucket.site.id
  depends_on = [aws_s3_bucket_public_access_block.site]
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "PublicReadForWebsite"
      Effect    = "Allow"
      Principal = "*"
      Action    = "s3:GetObject"
      Resource  = "${aws_s3_bucket.site.arn}/*"
    }]
  })
}

# Render index.html from a template, injecting the live API URL at apply time.
resource "aws_s3_object" "index" {
  bucket       = aws_s3_bucket.site.id
  key          = "index.html"
  content_type = "text/html"
  # templatefile injects the real API URL so the page knows where to call.
  content = templatefile("${path.module}/site/index.html.tftpl", {
    api_url = "${aws_apigatewayv2_api.http_api.api_endpoint}/news"
  })
  etag = filemd5("${path.module}/site/index.html.tftpl")
}
