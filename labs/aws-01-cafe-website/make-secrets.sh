#!/usr/bin/env bash
# Stores the café's 7 settings in AWS Secrets Manager. Use: make-secrets.sh us-east-1
# Safe to run again.
export AWS_PAGER=""
r=${1:?Which Region? For example: make-secrets.sh us-east-1}
put() {
  if out=$(aws secretsmanager create-secret --region "$r" --name "$1" --secret-string "$2" --query Name --output text 2>&1); then echo "✅ $out"
  elif echo "$out" | grep -q ResourceExistsException; then
    aws secretsmanager put-secret-value --region "$r" --secret-id "$1" --secret-string "$2" --query Name --output text | sed 's/^/✅ /;s/$/ (updated)/'
  else echo "❌ $1: $out"; exit 1; fi
}
put /cafe/dbUrl 127.0.0.1
put /cafe/dbName cafe_db
put /cafe/dbUser admin
put /cafe/dbPassword 'Lab123#'
put /cafe/currency '$'
put /cafe/timeZone America/New_York
put /cafe/showServerInfo false
