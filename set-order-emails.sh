#!/usr/bin/env bash
# Set the extra new-order notification recipients for a shop (Lambda env NOTIFY_EMAILS).
#   bash set-order-emails.sh <knits|jewelry> "a@example.com,b@example.com"
#
# Lambda replaces the whole environment on update, so this reads the current variables,
# changes only NOTIFY_EMAILS, and writes them all back (STRIPE_ENV etc. stay as they are).
set -euo pipefail

SHOP="${1:-}"; EMAILS="${2:-}"
case "$SHOP" in
  knits|jewelry) ;;
  *) echo 'usage: bash set-order-emails.sh <knits|jewelry> "a@example.com,b@example.com"'; exit 1 ;;
esac
[ -n "$EMAILS" ] || { echo "no email addresses given"; exit 1; }

export AWS_REGION=us-east-1
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
aws lambda get-function-configuration --function-name "$SHOP-api" \
  --query 'Environment.Variables' --output json > "$TMP/current.json"

python - "$TMP/current.json" "$EMAILS" "$TMP/env.json" <<'PY'
import json, sys
current, emails, out = sys.argv[1:]
env = json.load(open(current))
before = dict(env)
env["NOTIFY_EMAILS"] = ",".join(a.strip() for a in emails.split(",") if a.strip())
json.dump({"Variables": env}, open(out, "w"))
changed = {k for k in env if before.get(k) != env[k]}
assert changed <= {"NOTIFY_EMAILS"}, changed
print("keeping:", ", ".join(f"{k}={v}" for k, v in sorted(before.items()) if k != "NOTIFY_EMAILS"))
print("setting: NOTIFY_EMAILS=" + env["NOTIFY_EMAILS"])
PY

ENV_FILE="$(cd "$TMP" && (pwd -W 2>/dev/null || pwd))/env.json"   # aws.exe needs C:/... paths
aws lambda update-function-configuration --function-name "$SHOP-api" \
  --environment "file://$ENV_FILE" --query 'LastUpdateStatus' --output text
aws lambda wait function-updated --function-name "$SHOP-api"
echo "$SHOP order notifications now go to the shop mailbox + $EMAILS"
