"""Deploy an APPROVED model version to a serverless endpoint. Pass an older ARN to roll back."""
import json, sys, time, boto3
sys.path.insert(0, "pipeline")
from common import REGION, outputs

ENDPOINT = "ticket-triage"
out = outputs()
sm = boto3.client("sagemaker", region_name=REGION)

arn = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
if not arn:
    found = sm.list_model_packages(ModelPackageGroupName=out["ModelGroup"], ModelApprovalStatus="Approved",
                                   SortBy="CreationTime", SortOrder="Descending")["ModelPackageSummaryList"]
    if not found:
        sys.exit("No approved model version")
    arn = found[0]["ModelPackageArn"]
if sm.describe_model_package(ModelPackageName=arn)["ModelApprovalStatus"] != "Approved":
    sys.exit("Refusing to deploy: model version is not Approved")

name = f"ticket-triage-{int(time.time())}"
tags = [{"Key": "ModelPackageArn", "Value": arn}]
sm.create_model(ModelName=name, ExecutionRoleArn=out["SageMakerRole"],
                Containers=[{"ModelPackageName": arn}], Tags=tags)
sm.create_endpoint_config(EndpointConfigName=name, Tags=tags, ProductionVariants=[{
    "VariantName": "main", "ModelName": name,
    "ServerlessConfig": {"MemorySizeInMB": 2048, "MaxConcurrency": 2}}])
try:
    sm.describe_endpoint(EndpointName=ENDPOINT)
    sm.update_endpoint(EndpointName=ENDPOINT, EndpointConfigName=name)
except sm.exceptions.ClientError as e:
    if "Could not find" not in str(e):
        raise
    sm.create_endpoint(EndpointName=ENDPOINT, EndpointConfigName=name)
time.sleep(10)
sm.get_waiter("endpoint_in_service").wait(EndpointName=ENDPOINT)

# verify: right version is live and answers correctly
live = sm.describe_endpoint(EndpointName=ENDPOINT)["EndpointConfigName"]
assert live == name, f"Endpoint is serving {live}, expected {name}"
res = boto3.client("sagemaker-runtime", region_name=REGION).invoke_endpoint(
    EndpointName=ENDPOINT, ContentType="application/json",
    Body=json.dumps({"text": "I was charged twice this month"}))
pred = json.loads(res["Body"].read())
assert pred["label"] == "billing", pred
print("Deployed and verified:", arn, pred)
