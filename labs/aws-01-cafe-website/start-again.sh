#!/usr/bin/env bash
# Deletes everything YOU made in this lab, in both Regions, so you can start again.
# It touches only computers behind the cafe-web firewall, that firewall, and secrets named /cafe/...
# AWS Academy does not let students delete photos (images). They go away when you click End Lab.
export AWS_PAGER=""
acct=$(aws sts get-caller-identity --query Account --output text 2>/dev/null) || { echo "❌ AWS does not know you. Your key is missing or old: do Step 1 again."; exit 1; }
echo "This deletes your café computers, secrets and firewalls in account $acct."
read -r -p "Type yes to continue: " ok; [ "$ok" = yes ] || { echo "Nothing was deleted."; exit 0; }

clean() {
  r=$1
  ids=$(aws ec2 describe-instances --region $r --filters Name=instance.group-name,Values=cafe-web Name=instance-state-name,Values=pending,running,stopping,stopped --query 'Reservations[].Instances[].InstanceId' --output text)
  if [ -n "$ids" ]; then
    aws ec2 terminate-instances --region $r --instance-ids $ids >/dev/null && echo "$r: deleting computers, about 1 minute ..."
    aws ec2 wait instance-terminated --region $r --instance-ids $ids
  fi
  for s in $(aws secretsmanager list-secrets --region $r --filters Key=name,Values=/cafe/ --query 'SecretList[].Name' --output text); do
    aws secretsmanager delete-secret --region $r --secret-id "$s" --force-delete-without-recovery >/dev/null
  done
  for g in $(aws ec2 describe-security-groups --region $r --filters Name=group-name,Values=cafe-web --query 'SecurityGroups[].GroupId' --output text); do
    aws ec2 delete-security-group --region $r --group-id "$g" >/dev/null
  done
  echo "✅ $r is clean"
}
clean us-east-1 & clean us-west-2 & wait
n=$(aws ec2 describe-images --owners self --filters 'Name=name,Values=cafe-image*' --query 'length(Images)' --output text 2>/dev/null)
echo
echo "Now go back to Step 2."
if [ "${n:-0}" -gt 0 ]; then echo "In Step 6, call your new photo cafe-image-$((n + 1)), because the old photo stays until End Lab."; fi
