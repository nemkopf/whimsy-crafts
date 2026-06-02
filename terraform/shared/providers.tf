terraform {
  required_providers {
    aws = {
        source = "hashicorp/aws"
        version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = var.aws_region    #our main region
}

provider "aws" {
  alias = "us_east_1"    # needed for ACM - per AWS rules: a certificate must be stored in us-east-1 
                         # no matter what the operational region is
  region = "us-east-1"
}

resource "aws_route53_zone" "main" {
  name = var.domain_name
}
