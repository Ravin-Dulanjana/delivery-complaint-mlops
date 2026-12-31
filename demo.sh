#!/usr/bin/env bash
# Demo walkthrough. Run in AWS CloudShell: bash demo.sh  (press Enter to move on)
cd "$(dirname "$0")"
export AWS_REGION=us-east-1 AWS_PAGER=""
get() { aws cloudformation describe-stacks --stack-name delivery-complaint-guardrail --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text; }
export GUARDRAIL_ID=$(get GuardrailId)
export GUARDRAIL_VERSION=$(get GuardrailVersion)
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)

step() { echo; read -r -p "[press Enter]"; clear; echo "== $1"; echo; }

clear; echo "== Delivery complaint triage demo (synthetic data only)"
step "1. The registered model is manually approved and the endpoint is running"
aws sagemaker describe-model-package --model-package-name "arn:aws:sagemaker:us-east-1:$ACCOUNT:model-package/delivery-complaint-registry/1" --query '{Version:ModelPackageVersion,Approval:ModelApprovalStatus}'
aws sagemaker describe-endpoint --endpoint-name delivery-complaint --query '{Endpoint:EndpointName,Status:EndpointStatus}'

step "2. Signed request: approved model picks the category, Bedrock writes the summary"
cat events/complaint.json; echo; python3 app/triage.py events/complaint.json

step "3. Personal data is masked before it reaches either model"
cat events/complaint-pii.json; echo; python3 app/triage.py events/complaint-pii.json

step "4. A request without AWS credentials is refused"
curl -s -w '\nHTTP %{http_code}\n' -X POST https://runtime.sagemaker.us-east-1.amazonaws.com/endpoints/delivery-complaint/invocations -H 'Content-Type: application/json' -d @events/complaint.json

step "5. If Bedrock fails, the complaint goes to manual review"
BEDROCK_MODEL_ID=does-not-exist python3 app/triage.py events/complaint.json

step "6. Unsafe instructions are blocked by the guardrail"
cat events/complaint-unsafe.json; echo; python3 app/triage.py events/complaint-unsafe.json

step "End. Evidence for the other criteria is in docs/evidence.md"
