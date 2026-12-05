#!/usr/bin/env bash
# One-time: turn on API Gateway access logging for a shop.
#   bash enable-api-logs.sh <knits|jewelry>
#
# Applies ONLY the access-log group and the API stage. A plain `terraform apply` in
# shops/<shop>/infra would also roll the Lambda back to Terraform's stale settings
# (including STRIPE_ENV=test), so never run it without -target.
set -euo pipefail

SHOP="${1:-}"
case "$SHOP" in
  knits|jewelry) ;;
  *) echo "usage: bash enable-api-logs.sh <knits|jewelry>"; exit 1 ;;
esac

cd "$(dirname "$0")/shops/$SHOP/infra"
export MSYS_NO_PATHCONV=1   # keep Git Bash from rewriting the /aws/... log group name
terraform apply -input=false -auto-approve \
  -target=aws_cloudwatch_log_group.api_access \
  -target=aws_apigatewayv2_stage.default
