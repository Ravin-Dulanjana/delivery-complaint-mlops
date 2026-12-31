# Evidence checklist
Add a screenshot or link under each line.
- Pipeline run succeeded
- Failed-model test output
  - CI run, unit test step: https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52968745154
- Model Registry: version pending, then approved
- GitHub Actions deployment run (and one blocked run for an unapproved package)
  - Successful deployment: https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52967674573
  - Blocked while PendingManualApproval: https://github.com/Ravin-Dulanjana/delivery-complaint-mlops/actions/runs/52966604049
- Endpoint InService and authenticated response with modelVersion
- Normal, PII, unsafe and Bedrock outage runs of app/triage.py
- Resources deleted
