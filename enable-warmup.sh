#!/usr/bin/env bash
# One-time: create the 5-minute keep-warm schedule for a shop's API Lambda.
#   bash enable-warmup.sh <knits|jewelry>
#
# Deploy the backend first (its handler answers {"warmup": true} pings).
# Applies ONLY the schedule and its IAM role/policy. A plain `terraform apply` in
# shops/<shop>/infra would also roll the Lambda back to Terraform's stale settings
# (including STRIPE_ENV=test), so never run it without -target.
set -euo pipefail

SHOP="${1:-}"
case "$SHOP" in
  knits|jewelry) ;;
  *) echo "usage: bash enable-warmup.sh <knits|jewelry>"; exit 1 ;;
esac

cd "$(dirname "$0")/shops/$SHOP/infra"
export MSYS_NO_PATHCONV=1
terraform apply -input=false -auto-approve \
  -target=aws_iam_role.warmup_scheduler \
  -target=aws_iam_role_policy.warmup_invoke \
  -target=aws_scheduler_schedule.warmup
