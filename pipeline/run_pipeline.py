"""Create or update the SageMaker Pipeline (train -> evaluate -> gate -> register) and run it."""
import json, sys, tarfile, tempfile, boto3
from common import REGION, IMAGE, outputs

out = outputs()
bucket, role, group = out["Bucket"], out["SageMakerRole"], out["ModelGroup"]
s3 = boto3.client("s3", region_name=REGION)
sm = boto3.client("sagemaker", region_name=REGION)

with tempfile.NamedTemporaryFile(suffix=".tar.gz") as tmp:
    with tarfile.open(tmp.name, "w:gz") as tar:
        tar.add("src/train.py", arcname="train.py")
    s3.upload_file(tmp.name, bucket, "code/source.tar.gz")
s3.upload_file("data/tickets.csv", bucket, "data/tickets.csv")
source = f"s3://{bucket}/code/source.tar.gz"

register = {"Name": "Register", "Type": "RegisterModel", "Arguments": {
    "ModelPackageGroupName": group,
    "ModelApprovalStatus": "PendingManualApproval",
    "InferenceSpecification": {
        "Containers": [{"Image": IMAGE,
            "ModelDataUrl": {"Get": "Steps.Train.ModelArtifacts.S3ModelArtifacts"},
            "Environment": {"SAGEMAKER_PROGRAM": "train.py", "SAGEMAKER_SUBMIT_DIRECTORY": source}}],
        "SupportedContentTypes": ["application/json"],
        "SupportedResponseMIMETypes": ["application/json"]}}}

definition = {"Version": "2020-12-01",
 "Parameters": [{"Name": "MinF1", "Type": "Float", "DefaultValue": 0.8}],
 "Steps": [
  {"Name": "Train", "Type": "Training", "Arguments": {
    "AlgorithmSpecification": {"TrainingImage": IMAGE, "TrainingInputMode": "File",
        "MetricDefinitions": [{"Name": "macro_f1", "Regex": "macro_f1=([0-9\\.]+)"}]},
    "HyperParameters": {"sagemaker_program": json.dumps("train.py"),
        "sagemaker_submit_directory": json.dumps(source)},
    "InputDataConfig": [{"ChannelName": "train", "DataSource": {"S3DataSource": {
        "S3DataType": "S3Prefix", "S3Uri": f"s3://{bucket}/data/"}}}],
    "OutputDataConfig": {"S3OutputPath": f"s3://{bucket}/models/"},
    "ResourceConfig": {"InstanceType": "ml.m5.large", "InstanceCount": 1, "VolumeSizeInGB": 5},
    "StoppingCondition": {"MaxRuntimeInSeconds": 600},
    "RoleArn": role}},
  {"Name": "Gate", "Type": "Condition", "Arguments": {
    "Conditions": [{"Type": "GreaterThanOrEqualTo",
        "LeftValue": {"Get": "Steps.Train.FinalMetricDataList['macro_f1'].Value"},
        "RightValue": {"Get": "Parameters.MinF1"}}],
    "IfSteps": [register],
    "ElseSteps": [{"Name": "Rejected", "Type": "Fail",
        "Arguments": {"ErrorMessage": "macro_f1 below threshold; model not registered"}}]}}]}

kwargs = dict(PipelineName="ticket-triage", PipelineDefinition=json.dumps(definition), RoleArn=role)
try:
    sm.create_pipeline(**kwargs)
except sm.exceptions.ClientError as e:
    if "already exists" not in str(e).lower() and "must be unique" not in str(e).lower():
        raise
    sm.update_pipeline(**kwargs)

params = [{"Name": "MinF1", "Value": sys.argv[1]}] if len(sys.argv) > 1 else []
run = sm.start_pipeline_execution(PipelineName="ticket-triage", PipelineParameters=params)
print(run["PipelineExecutionArn"])
