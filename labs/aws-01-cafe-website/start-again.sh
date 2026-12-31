#!/usr/bin/env bash
# Deletes everything YOU made in this lab, in both Regions, so you can start again.
# It touches only machines behind the cafe-web firewall, and things named cafe-... or /cafe/...
export AWS_PAGER=""
acct=$(aws sts get-caller-identity --query Account --output text 2>/dev/null) || { echo "❌ AWS does not know you. Your key is missing or old: do Step 1 again."; exit 1; }
echo "This deletes your café machines, images, secrets, firewalls and login key in account $acct."
read -r -p "Type yes to continue: " ok; [ "$ok" = yes ] || { echo "Nothing was deleted."; exit 0; }

clean() {
  r=$1
  ids=$(aws ec2 describe-instances --region $r --filters Name=instance.group-name,Values=cafe-web Name=instance-state-name,Values=pending,running,stopping,stopped --query 'Reservations[].Instances[].InstanceId' --output text)
  if [ -n "$ids" ]; then
    aws ec2 terminate-instances --region $r --instance-ids $ids >/dev/null && echo "$r: deleting machines, about 1 minute ..."
    aws ec2 wait instance-terminated --region $r --instance-ids $ids
  fi
  aws ec2 describe-images --region $r --owners self --filters 'Name=name,Values=cafe-*' --query 'Images[].[ImageId,BlockDeviceMappings[0].Ebs.SnapshotId]' --output text | while read -r ami snap; do
    [ -z "$ami" ] && continue
    aws ec2 deregister-image --region $r --image-id "$ami" >/dev/null
    [ "$snap" != None ] && aws ec2 delete-snapshot --region $r --snapshot-id "$snap" >/dev/null
  done
  for s in $(aws secretsmanager list-secrets --region $r --filters Key=name,Values=/cafe/ --query 'SecretList[].Name' --output text); do
    aws secretsmanager delete-secret --region $r --secret-id "$s" --force-delete-without-recovery >/dev/null
  done
  for g in $(aws ec2 describe-security-groups --region $r --filters Name=group-name,Values=cafe-web --query 'SecurityGroups[].GroupId' --output text); do
    aws ec2 delete-security-group --region $r --group-id "$g" >/dev/null
  done
  aws ec2 delete-key-pair --region $r --key-name cafe-key >/dev/null 2>&1
  echo "✅ $r is clean"
}
clean us-east-1 & clean us-west-2 & wait
rm -f "$(dirname "$0")/cafe-key.pem"
echo "Start again at Step 2. If your key is old, start at Step 1."
