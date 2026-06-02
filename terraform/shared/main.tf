resource "aws_acm_certificate" "wildcard" {
  provider = aws.us_east_1
  domain_name = "*.${var.domain_name}"
  subject_alternative_names = [var.domain_name]
  validation_method = "DNS"
  lifecycle {
    create_before_destroy = true
  }
}

resource "aws_route53_record" "cert_validation" {
    for_each = {
        for dvo in aws_acm_certificate.wildcard.domain_validation_options : dvo.resource_record_name => {
            name   = dvo.resource_record_name
            type   = dvo.resource_record_type
            record = dvo.resource_record_value
        }...
    }
    allow_overwrite = true

    zone_id = aws_route53_zone.main.zone_id
    name    = each.value[0].name
    type    = each.value[0].type
    records = [each.value[0].record]
    ttl     = 60
}

resource "aws_acm_certificate_validation" "wildcard" {
  provider = aws.us_east_1
  certificate_arn = aws_acm_certificate.wildcard.arn
  validation_record_fqdns = [for r in aws_route53_record.cert_validation : r.fqdn]
}