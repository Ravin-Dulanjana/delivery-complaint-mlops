# Evidence

## Pipeline run
![Pipeline steps succeeded](evidence/07-pipeline-succeeded.png)

## Release gate, including a model that must fail
[CI run](https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52968745154)

![Gate tests](evidence/08-gate-tests.png)

## Approval and deployment
[Blocked while PendingManualApproval](https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52966604049)

![Blocked deployment](evidence/09-deploy-blocked.png)

[Successful deployment](https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52967674573)

![Successful deployment](evidence/10-deploy-succeeded.png)

![Approved and InService](evidence/01-approved-and-inservice.png)

## Authenticated inference
![Signed request](evidence/02-signed-request.png)

![Unsigned request refused](evidence/04-unsigned-refused.png)

## Foundation model safety
![Personal data masked](evidence/03-pii-masked.png)

![Unsafe input blocked](evidence/06-unsafe-blocked.png)

## Dependency failure
![Bedrock outage](evidence/05-bedrock-outage.png)

## Rollback
Procedure and checks are in the [decision note](decision-note.md). A live rollback was not run.

## Cleanup
AWS resources are deleted after the demo is recorded.
