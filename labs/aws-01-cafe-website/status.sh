#!/usr/bin/env bash
# Shows your café machines in both Regions: state, login command and web address.
export AWS_PAGER=""
aws sts get-caller-identity --query Account --output text >/dev/null 2>&1 || { echo "❌ AWS does not know you. Your key is missing or old: do Step 1 again."; exit 1; }
found=0
for r in us-east-1 us-west-2; do
  while read -r name state ip; do
    [ -z "$name" ] && continue
    found=1
    echo "$name  ($r)  $state"
    if [ "$state" = running ] && [ "$ip" != None ]; then
      echo "   login: ssh -i ~/cafe/cafe-key.pem ec2-user@$ip"
      echo "   web  : http://$ip"
    fi
  done < <(aws ec2 describe-instances --region $r --filters Name=tag:Lab,Values=cafe Name=instance-state-name,Values=pending,running,stopping,stopped \
    --query 'Reservations[].Instances[].[Tags[?Key==`Name`]|[0].Value,State.Name,PublicIpAddress]' --output text)
done
[ $found = 1 ] || echo "You have no café machines."
