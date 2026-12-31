# Delivery complaint triage (Applied AI Deployment assignment)

A food distributor's support team receives delivery complaints. A custom classifier on SageMaker AI picks the queue (short_shipment, damaged_goods, quality, billing). Amazon Nova Lite on Amazon Bedrock writes a short summary and handover note. All data is synthetic.

## Proposal
Customer support staff at a food distributor receive delivery complaints and must route each one quickly. A custom text classifier, trained on synthetic complaints, predicts the category. A foundation model on Amazon Bedrock then writes a short summary and handover note from the masked complaint. The data is synthetic and the platform is AWS. One failure scenario is Bedrock being unavailable: the complaint is still classified and goes to manual review without a summary, so handling slows but nothing is lost or wrongly actioned.

## Architecture
```mermaid
flowchart LR
  subgraph Release
    D[Synthetic CSV in S3] --> T[SageMaker Pipeline: train, evaluate]
    T --> G{Release criteria}
    G -- fail --> X[Pipeline fails]
    G -- pass --> R[Model Registry: pending approval]
    R -- manual approval --> A[GitHub Actions deploy, OIDC]
    A --> E[SageMaker endpoint]
  end
  subgraph Request
    U[Complaint] --> M[Mask PII] --> I[Guardrail on input] --> E
    E --> B[Bedrock summary] --> V[Schema and PII check] --> O[Guardrail on output] --> Q[Queue]
    I -. blocked or down .-> H[Manual review]
    E -. down or low score .-> H
    B -. down .-> H
    V -. invalid .-> H
    O -. blocked .-> H
  end
```

## Run the tests (no AWS needed)
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
```
`test_model_trained_on_scrambled_labels_fails` is the failed-model test.

## Deploy (AWS CloudShell, us-east-1)
```bash
export AWS_REGION=us-east-1
export WORKSHOP_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
bash scripts/deploy.sh v1
bash scripts/setup-github-iam.sh repo:GITHUB_USER/delivery-complaint-mlops:ref:refs/heads/main
```
Add the printed values as GitHub repository variables: AWS_REGION, AWS_DEPLOY_ROLE_ARN, AWS_MODEL_EXECUTION_ROLE_ARN, WORKSHOP_ACCOUNT_ID, WORKSHOP_STACK. Approve the model package in SageMaker Studio, then run the **Deploy approved SageMaker release** workflow with its ARN.

## Run the application
```bash
aws cloudformation deploy --template-file guardrail.yaml --stack-name delivery-complaint-guardrail
export GUARDRAIL_ID=$(aws cloudformation describe-stacks --stack-name delivery-complaint-guardrail --query "Stacks[0].Outputs[?OutputKey=='GuardrailId'].OutputValue" --output text)
export GUARDRAIL_VERSION=$(aws cloudformation describe-stacks --stack-name delivery-complaint-guardrail --query "Stacks[0].Outputs[?OutputKey=='GuardrailVersion'].OutputValue" --output text)
python3 app/triage.py events/complaint.json
python3 app/triage.py events/complaint-pii.json
python3 app/triage.py events/complaint-unsafe.json
BEDROCK_MODEL_ID=does-not-exist python3 app/triage.py events/complaint.json
```
Inference is authenticated: the endpoint only accepts IAM signed requests.

## Evidence
Links and screenshots: [docs/evidence.md](docs/evidence.md). Design decisions: [docs/decision-note.md](docs/decision-note.md).

## Reused code and own changes
The pipeline, registry, deployment workflow, containers, CloudFormation templates and serving code are adapted from [rav94/sagemaker-ai-signal-to-action-workshop](https://github.com/rav94/sagemaker-ai-signal-to-action-workshop) (MIT, Copyright Ravindu Fernando).

Changes made on top, with help from an AI assistant: new use case and synthetic data, a two part release gate, the failed-model test, the triage application (PII masking, guardrail on input and output, output validation, fallbacks), the guardrail template and the documentation.

## Clean up
Delete the endpoint and the CloudFormation stacks after capturing evidence.
