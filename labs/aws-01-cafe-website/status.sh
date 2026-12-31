#!/usr/bin/env bash
# Shows your café machines in both Regions: state, login command and web address.
export AWS_PAGER=""
aws sts get-caller-identity --query Account --output text >/dev/null 2>&1 || { echo "❌ AWS does not know you. Your key is missing or old: do Step 1 again."; exit 1; }
found=0
for r in us-east-1 us-west-2; do
  while read -r id name state ip; do
    [ -z "$id" ] && continue
    found=1
    [ "$name" = None ] && name="(no name yet)"
    echo "$name in $r: $state"
    echo "   ID   : $id"
    if [ "$state" = running ] && [ "$ip" != None ]; then
      echo "   web  : http://$ip"
    fi
  done < <(aws ec2 describe-instances --region $r --filters Name=instance.group-name,Values=cafe-web Name=instance-state-name,Values=pending,running,stopping,stopped \
    --query 'Reservations[].Instances[].[InstanceId,Tags[?Key==`Name`]|[0].Value,State.Name,PublicIpAddress]' --output text)
done
[ $found = 1 ] || echo "You have no café machines."
