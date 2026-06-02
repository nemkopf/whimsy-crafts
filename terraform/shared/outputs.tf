output "route53_zone_id" {
  description = "Used by other terraform configs to create DNS records"
  value = aws_route53_zone.main.zone_id
}

output "route53_name_servers" {
  description = "Copy these into your domain registrar after first apply"
  value = aws_route53_zone.main.name_servers
}

output "certificate_arn" {
  description = "Wildcard cert ARN — reference this in CloudFront distributions"
  value = aws_acm_certificate.wildcard.arn
}