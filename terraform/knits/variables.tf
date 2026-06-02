variable "aws_region" {
  description = "Primary AWS region"
  type = string
  default = "us-east-1"
}

variable "domain_name" {
  description = "Root domain"
  type = string
  default = "whimsy-crafts.com"
}