#!/usr/bin/env bash
# Saves the key you copied from AWS Academy, then checks that it works.
mkdir -p ~/.aws; chmod 700 ~/.aws
echo "Paste your key here (Ctrl+Shift+V). Then press Enter, and then Ctrl+D."
echo
text=$(cat)
if ! echo "$text" | grep -q '^aws_session_token'; then
  echo; echo "❌ This is not the whole key. Copy all the text, from [default] to the end, and try again."; exit 1
fi
(umask 077; printf '%s\n' "$text" > ~/.aws/credentials); chmod 600 ~/.aws/credentials
echo
if ! acct=$(AWS_PAGER="" aws sts get-caller-identity --query Account --output text 2>/dev/null); then
  echo "❌ Your key does not work. Copy the key again."; exit 1
fi
if ! AWS_PAGER="" aws ec2 describe-vpcs >/dev/null 2>&1; then
  echo "❌ This is an old key, or the lab is not ready. Is the dot green? Reload the lab page, and copy the key again."; exit 1
fi
echo "✅ Your key works. Your account number is $acct"
