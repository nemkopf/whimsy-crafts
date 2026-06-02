variable "subdomain" {
  description = "e.g. knits — combined with domain_name to form knits.whimsy-crafts.com"
  type = string
}

variable "domain_name" {
  description = "Root domain, e.g. whimsy-crafts.com"
  type = string
}

variable "zone_id" {
  description = "Route53 hosted zone ID — from shared outputs"
  type = string
}

variable "certificate_arn" {
  description = "ACM wildcard cert ARN — from shared outputs"
  type = string
}
