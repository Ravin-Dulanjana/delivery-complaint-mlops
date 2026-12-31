#!/usr/bin/env bash
# Finishes deleting the Studio stack when leftover Studio security groups block it.
export AWS_REGION=us-east-1 AWS_PAGER=""
stack=delivery-complaint-studio

echo "== Why it failed"
aws cloudformation describe-stack-events --stack-name $stack --query "StackEvents[?ResourceStatus=='DELETE_FAILED'].[LogicalResourceId,ResourceStatusReason]" --output text | head -5

vpc=$(aws cloudformation describe-stack-resources --stack-name $stack --query "StackResources[?LogicalResourceId=='StudioVpc'].PhysicalResourceId" --output text)
if [[ "$vpc" == vpc-* ]]; then
  groups=$(aws ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc" --query "SecurityGroups[?GroupName!='default'].GroupId" --output text)
  # The groups refer to each other, so remove all their rules before deleting them.
  for g in $groups; do
    for kind in ingress egress; do
      [[ $kind == ingress ]] && field=IpPermissions || field=IpPermissionsEgress
      rules=$(aws ec2 describe-security-groups --group-ids "$g" --query "SecurityGroups[0].$field" --output json)
      [[ "$rules" != "[]" ]] && aws ec2 revoke-security-group-$kind --group-id "$g" --ip-permissions "$rules" >/dev/null
    done
  done
  for g in $groups; do aws ec2 delete-security-group --group-id "$g" >/dev/null && echo "Deleted leftover group $g"; done
fi

echo "== Deleting the Studio stack again"
aws cloudformation delete-stack --stack-name $stack
if aws cloudformation wait stack-delete-complete --stack-name $stack; then
  echo "$stack: deleted"
else
  echo "$stack: FAILED"
  aws cloudformation describe-stack-events --stack-name $stack --query "StackEvents[?ResourceStatus=='DELETE_FAILED'].[LogicalResourceId,ResourceStatusReason]" --output text | head -5
  [[ "$vpc" == vpc-* ]] && aws ec2 describe-network-interfaces --filters "Name=vpc-id,Values=$vpc" --query "NetworkInterfaces[].[NetworkInterfaceId,Description,Status]" --output text
fi
echo "== Project stacks left (should be empty)"
aws cloudformation describe-stacks --query "Stacks[?starts_with(StackName,'delivery-complaint')].[StackName,StackStatus]" --output text
