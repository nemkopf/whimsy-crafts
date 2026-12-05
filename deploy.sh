#!/usr/bin/env bash
# Deploy a shop to production.
#   bash deploy.sh <knits|jewelry> <backend|frontend>
#
# backend:  uploads shops/<shop>/backend/deploy.zip to the <shop>-api Lambda
#           (build the zip first with the download+patch pattern)
# frontend: syncs shops/<shop>/frontend/dist to S3 (never touches images/)
#           and invalidates the CloudFront cache
set -euo pipefail

SHOP="${1:-}"; PART="${2:-}"
case "$SHOP" in
  knits)   CF_ID=E3C6T6Q7U6RR1W ;;
  jewelry) CF_ID=E3BJXRC9R15WPY ;;
  *) echo "usage: bash deploy.sh <knits|jewelry> <backend|frontend>"; exit 1 ;;
esac

# pwd -W gives C:/... on Git Bash, which the Windows aws.exe needs inside fileb://
ROOT="$(cd "$(dirname "$0")" && (pwd -W 2>/dev/null || pwd))/shops/$SHOP"
export AWS_REGION=us-east-1

case "$PART" in
  backend)
    aws lambda update-function-code --function-name "$SHOP-api" \
      --zip-file "fileb://$ROOT/backend/deploy.zip" \
      --query '[FunctionName,LastUpdateStatus]' --output text
    aws lambda wait function-updated --function-name "$SHOP-api"
    echo "$SHOP backend deployed"
    ;;
  frontend)
    aws s3 sync "$ROOT/frontend/dist/" "s3://$SHOP.whimsy-crafts.com" --delete --exclude "images/*"
    aws cloudfront create-invalidation --distribution-id "$CF_ID" --paths "/*" \
      --query 'Invalidation.Status' --output text
    echo "$SHOP frontend deployed"
    ;;
  *) echo "usage: bash deploy.sh <knits|jewelry> <backend|frontend>"; exit 1 ;;
esac
