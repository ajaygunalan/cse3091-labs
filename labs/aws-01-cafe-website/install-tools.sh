#!/usr/bin/env bash
# Step 0: checks the tools this lab needs, and installs the AWS CLI. No admin rights needed.
# Safe to run again.
set -e
missing=""
for t in curl unzip ssh; do command -v "$t" >/dev/null || missing="$missing $t"; done
if [ -n "$missing" ]; then
  echo "❌ Missing:$missing"
  echo "   Ubuntu: sudo apt-get install -y curl unzip openssh-client   (on a lab PC, call your teacher)"
  exit 1
fi

real_aws=""
for a in "$HOME/.local/bin/aws" /usr/local/bin/aws /opt/homebrew/bin/aws /usr/bin/aws; do
  if [ -x "$a" ] && "$a" --version 2>/dev/null | grep -q '^aws-cli/2'; then real_aws="$a"; break; fi
done

if [ -z "$real_aws" ]; then
  case "$(uname -s)-$(uname -m)" in
    Linux-x86_64)  zip=awscli-exe-linux-x86_64.zip ;;
    Linux-aarch64) zip=awscli-exe-linux-aarch64.zip ;;
    Darwin-*) echo "🍎 Mac: run 'brew install awscli', then run this script again."; exit 1 ;;
    *) echo "❌ This lab needs Linux or a Mac."; exit 1 ;;
  esac
  echo "Downloading the AWS CLI (about 80 MB) ..."
  tmp=$(mktemp -d)
  curl -fsSL "https://awscli.amazonaws.com/$zip" -o "$tmp/awscli.zip"
  unzip -q "$tmp/awscli.zip" -d "$tmp"
  "$tmp/aws/install" -i "$HOME/.local/aws-cli" -b "$HOME/.local/bin" --update >/dev/null
  rm -rf "$tmp"
  real_aws="$HOME/.local/bin/aws"
fi

# Put the real AWS CLI first, before the simulator's 'aws' from the older labs.
dir=$(dirname "$real_aws")
rc="$HOME/.bashrc"; [ "$(uname -s)" = Darwin ] && rc="$HOME/.zshrc"
line="export PATH=\"$dir:\$PATH\"  # cse3091 aws cli"
grep -qF "$line" "$rc" 2>/dev/null || echo "$line" >> "$rc"

"$real_aws" configure set region us-east-1
"$real_aws" configure set cli_pager ""
"$real_aws" configure set output text
echo "✅ curl, unzip and ssh are here"
echo "✅ $("$real_aws" --version | cut -d' ' -f1)"
echo "Now close this terminal and open a new one."
