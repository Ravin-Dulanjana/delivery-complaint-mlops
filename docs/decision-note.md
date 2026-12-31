# Technical decision note

**Architecture.** A TF-IDF and logistic regression classifier is enough for four short-text categories, trains in minutes and is cheap to serve. SageMaker Pipelines builds and evaluates it. GitHub Actions deploys it, so the training side has no right to change the endpoint. GitHub uses OIDC, so no AWS keys are stored. Bedrock is used only for the summary, not for routing.

**Release criteria.** On a stratified 25% hold-out: macro F1 at least 0.75 and every category's recall at least 0.60. Macro F1 treats categories equally. The recall floor stops a model that keeps missing one type of complaint. A passing model is registered as PendingManualApproval and only an approved package can be deployed. Limitation: the data is small and synthetic, so the scores do not predict real performance.

**Foundation model safety.** Email, phone and card numbers are masked by pattern before anything leaves the application. A Bedrock guardrail then masks names and addresses and blocks harmful content and prompt attacks. The model reply must be JSON with three known keys, within word limits and free of personal data, and it passes the guardrail again. Limitation: pattern and model based masking can miss unusual formats.

**Failure handling.** AWS calls have timeouts and limited retries. If the guardrail, endpoint or Bedrock fails, the output is invalid or the classifier score is below 0.40, the complaint goes to manual review. If the guardrail cannot run, no text is sent onward.

**Rollback.** Deploy the previous approved model package ARN again with the same workflow. Verify by checking the endpoint is InService, invoking it and confirming that modelVersion is the previous release. The workflow also has an optional blue/green drill where a CloudWatch latency alarm restores the old endpoint configuration. It is off in normal deployments and was not run for this submission, because only one model version has been released.
