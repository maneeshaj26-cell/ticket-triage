# Technical decision note: support ticket triage

**Architecture.** AWS in ap-south-1. A SageMaker Pipeline trains a TF-IDF + logistic regression classifier (account, location, notifications, billing). It is small, fast and cheap, which suits short support tickets. A serverless endpoint avoids idle cost, at the price of cold starts. Amazon Nova Lite on Bedrock (APAC inference profile, so requests may be processed in other APAC regions) writes the handover note.

**Registration and release criteria.** Macro-F1 >= 0.80 on a stratified 25% hold-out. Macro-F1 weights each team equally, so one weak class cannot hide behind the others. Passing models are registered as PendingManualApproval. A person approves; a separate manual workflow deploys only Approved versions and verifies the live endpoint. The data is templated and synthetic, so scores are optimistic and say little about real-world accuracy.

**Access.** Inference requires IAM SigV4 authentication. GitHub uses short-lived OIDC credentials; no keys are stored.

**Foundation model safety.** PII is masked before the call (regex for email, phone, NIC, card and coordinates; Comprehend for names and addresses). Detection is not perfect, especially for non-English text. A Bedrock Guardrail filters harmful content and prompt attacks. The output must be JSON with fixed fields, allowed urgency values, length limits, and no links or PII; otherwise it is discarded.

**Failure handling.** Timeouts and limited retries. If the classifier fails or confidence is below 0.5, the ticket goes to manual triage. If masking, the guardrail or Bedrock fails, no summary is shown and the ticket is flagged for manual review. Nothing is sent to the model if masking fails.

**Rollback.** Run the Deploy workflow with the ARN of the previous Approved version. Verify that the workflow's smoke test passes, that the endpoint configuration's ModelPackageArn tag matches that version, and that a sample ticket is classified correctly. If the bad version must not return, set it to Rejected.
