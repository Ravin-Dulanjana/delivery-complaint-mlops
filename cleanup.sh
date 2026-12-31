#!/usr/bin/env bash
# Deletes every AWS stack this project created. Run in AWS CloudShell: bash cleanup.sh
export AWS_REGION=us-east-1 AWS_PAGER=""
s=delivery-complaint

echo "This permanently deletes the endpoint, models, pipeline, Studio, guardrail,"
echo "GitHub deploy roles, S3 files and container images of '$s'. It cannot be undone."
read -r -p "Type delete to continue: " answer
[[ "$answer" == delete ]] || { echo "Nothing deleted."; exit 1; }

remove() {
  aws cloudformation describe-stacks --stack-name "$1" >/dev/null 2>&1 || { echo "$1: not found, skipping"; return; }
  echo "Deleting $1 ..."
  aws cloudformation delete-stack --stack-name "$1"
  aws cloudformation wait stack-delete-complete --stack-name "$1" && echo "$1: deleted" || echo "$1: FAILED"
}

remove $s
remove $s-studio
remove $s-pipeline
for arn in $(aws sagemaker list-model-packages --model-package-group-name $s-registry --model-package-type Versioned --query 'ModelPackageSummaryList[].ModelPackageArn' --output text 2>/dev/null); do
  aws sagemaker delete-model-package --model-package-name "$arn" && echo "Deleted model version $arn"
done
remove $s-registry
remove $s-guardrail
remove $s-github-iam
bucket=$(aws cloudformation describe-stacks --stack-name $s-assets --query "Stacks[0].Outputs[?OutputKey=='ArtifactBucket'].OutputValue | [0]" --output text 2>/dev/null)
[[ -n "$bucket" && "$bucket" != None ]] && aws s3 rm "s3://$bucket" --recursive --only-show-errors
remove $s-assets

echo; echo "== Check: endpoints still running (should be empty)"
aws sagemaker list-endpoints --query 'Endpoints[].EndpointName'
echo "== Check: project stacks left (should be empty)"
aws cloudformation describe-stacks --query "Stacks[?starts_with(StackName,'$s')].[StackName,StackStatus]" --output text
