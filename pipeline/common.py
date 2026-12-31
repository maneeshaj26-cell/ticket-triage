import os, boto3

REGION = os.environ.get("AWS_REGION", "ap-south-1")
STACK = os.environ.get("STACK_NAME", "ticket-triage")
# AWS-owned scikit-learn image for ap-south-1
IMAGE = "720646828776.dkr.ecr.ap-south-1.amazonaws.com/sagemaker-scikit-learn:1.2-1-cpu-py3"

def outputs():
    stack = boto3.client("cloudformation", region_name=REGION).describe_stacks(StackName=STACK)["Stacks"][0]
    return {o["OutputKey"]: o["OutputValue"] for o in stack["Outputs"]}
