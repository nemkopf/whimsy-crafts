#!/usr/bin/env bash
# Deploy a shop (or the whimsy-crafts.com landing page) to production.
#   bash deploy.sh <knits|jewelry> <backend|frontend>
#   bash deploy.sh landing frontend
#
# backend:  uploads shops/<shop>/backend/deploy.zip to the <shop>-api Lambda
#           (build the zip first with the download+patch pattern)
# frontend: syncs the built dist/ folder to S3 (never touches images/)
#           and invalidates the CloudFront cache
set -euo pipefail

SHOP="${1:-}"; PART="${2:-}"
USAGE="usage: bash deploy.sh <knits|jewelry> <backend|frontend>  |  bash deploy.sh landing frontend"
# pwd -W gives C:/... on Git Bash, which the Windows aws.exe needs inside fileb://
REPO="$(cd "$(dirname "$0")" && (pwd -W 2>/dev/null || pwd))"
case "$SHOP" in
  knits)   CF_ID=E3C6T6Q7U6RR1W; BUCKET=knits.whimsy-crafts.com;   ROOT="$REPO/shops/knits";   DIST="$ROOT/frontend/dist" ;;
  jewelry) CF_ID=E3BJXRC9R15WPY; BUCKET=jewelry.whimsy-crafts.com; ROOT="$REPO/shops/jewelry"; DIST="$ROOT/frontend/dist" ;;
  landing) CF_ID=E1MC8GANB7E9D;  BUCKET=whimsy-crafts.com;         ROOT="$REPO/landing";       DIST="$ROOT/dist" ;;
  *) echo "$USAGE"; exit 1 ;;
esac
export AWS_REGION=us-east-1

case "$PART" in
  backend)
    [ "$SHOP" = landing ] && { echo "the landing page has no backend"; exit 1; }
    aws lambda update-function-code --function-name "$SHOP-api" \
      --zip-file "fileb://$ROOT/backend/deploy.zip" \
      --query '[FunctionName,LastUpdateStatus]' --output text
    aws lambda wait function-updated --function-name "$SHOP-api"
    echo "$SHOP backend deployed"
    ;;
  frontend)
    # 1) new hashed assets first, 2) then index.html, which points at them, 3) then remove old assets —
    #    so a visitor never gets an index.html whose assets are missing.
    # index.html is "no-cache" so browsers always check for a new version after a deploy;
    # the assets/ files get new names on every build, so they can stay cached.
    aws s3 sync "$DIST/" "s3://$BUCKET" --exclude "images/*" --exclude "index.html"
    aws s3 cp "$DIST/index.html" "s3://$BUCKET/index.html" \
      --cache-control "no-cache" --content-type "text/html; charset=utf-8"
    aws s3 sync "$DIST/" "s3://$BUCKET" --delete --exclude "images/*" --exclude "index.html"
    aws cloudfront create-invalidation --distribution-id "$CF_ID" --paths "/*" \
      --query 'Invalidation.Status' --output text
    echo "$SHOP frontend deployed"
    ;;
  *) echo "$USAGE"; exit 1 ;;
esac
