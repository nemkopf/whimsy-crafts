variable "aws_region" {
  description = "Main operational region, e.g. us-east-1"
  type = string
  default = "us-east-1"
}

variable "domain_name" {
  description = "Main domain, e.g. whimsy-crafts.com"
  type = string
  default = "whimsy-crafts.com"
}