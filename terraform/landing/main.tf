data "aws_route53_zone" "main" {
  name = var.domain_name
}

data "aws_acm_certificate" "wildcard" {
  domain = "*.${var.domain_name}"
  statuses = ["ISSUED"]
}

module "landing" {
  source = "../modules/shop"

  subdomain = ""
  domain_name = var.domain_name
  zone_id = data.aws_route53_zone.main.zone_id
  certificate_arn = data.aws_acm_certificate.wildcard.arn
}