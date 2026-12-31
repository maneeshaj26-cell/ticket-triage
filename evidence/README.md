# Evidence
Save each screenshot in this folder with the file name below, from your own run.

| File | What it must show | Rubric item |
|---|---|---|
| 01-pipeline.png | SageMaker pipeline execution succeeded | Automated pipeline |
| 02-gate-test.png | `python -m pytest -v -s` output, including the failing model | Gate and failure test |
| 03-registry.png | Model version and Approved status | Registry, versioning, approval |
| 04-deploy.png | Deploy workflow passed, with its "Deployed and verified" line | CI/CD, verification |
| 05-auth.png | Unsigned call returns 403 and signed call succeeds | Authenticated inference |
| 06-fm.png | `triage.py` output with masked `sent_to_fm` and a note | FM integration, PII, validation |
| 07-guardrail.png | Prompt attack blocked | Safety |
| 08-failure.png | Bedrock failure flagged for manual review | Failure handling |

Demo video link: _add here_

Rollback is explained in the decision note; a live rollback is not required.
