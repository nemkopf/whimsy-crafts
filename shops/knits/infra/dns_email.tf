# ---------------------------------------------------------------------------
# Email DNS records for whimsy-crafts.com (Zoho Mail Lite)
# ---------------------------------------------------------------------------

# TXT records — verification + SPF combined in one record (same name+type)
resource "aws_route53_record" "zoho_txt" {
  zone_id = data.aws_route53_zone.main.zone_id
  name    = "whimsy-crafts.com"
  type    = "TXT"
  ttl     = 300
  records = [
    "zoho-verification=zb07501968.zmverify.zoho.com",
    "v=spf1 include:zoho.com ~all",
  ]
}

# MX records — receive mail at *@whimsy-crafts.com via Zoho
resource "aws_route53_record" "zoho_mx" {
  zone_id = data.aws_route53_zone.main.zone_id
  name    = "whimsy-crafts.com"
  type    = "MX"
  ttl     = 300
  records = [
    "10 mx.zoho.com.",
    "20 mx2.zoho.com.",
    "50 mx3.zoho.com.",
  ]
}

# DKIM — public key for zmail selector
resource "aws_route53_record" "zoho_dkim" {
  zone_id = data.aws_route53_zone.main.zone_id
  name    = "zmail._domainkey.whimsy-crafts.com"
  type    = "TXT"
  ttl     = 300
  records = ["v=DKIM1; k=rsa; p=MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQDgVar0VeyL++E93v1nbfvhddjTzXMuMg+cTc90pij5QLDJAInHw++8lIp/OaA7EBcfztOBG7CBDwSK4GdWcKAtOnlS49H9JjjNXOmffcd42AUViuMXJD1dOn15Y+kYNBZFlykaPErMRQ/yJuw6+O12MOEmEHU+9lMNIXnaF5tEEQIDAQAB"]
}
