output "s3_bucket_name" {
  description = "Upload built React files here"
  value       = aws_s3_bucket.site.bucket
}

output "cloudfront_distribution_id" {
  description = "Invalidate cache here after each deployment"
  value       = aws_cloudfront_distribution.site.id
}