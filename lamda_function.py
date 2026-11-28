# AWS Cloud Cost Optimizer - aws-bill-killer
# EventBridge (daily) -> Lambda -> Stop idle EC2 + Report unused EBS
import boto3
import os
from datetime import datetime

ec2 = boto3.client('ec2')

# Only instances with this tag will be stopped - safety feature
TAG_KEY = "AutoStop"
TAG_VALUE = "True"
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"

def get_tagged_instances():
    """Find running EC2 instances with Tag AutoStop=True"""
    response = ec2.describe_instances(
        Filters=[
            {"Name": f"tag:{TAG_KEY}", "Values": [TAG_VALUE]},
            {"Name": "instance-state-name", "Values": ["running"]}
        ]
    )
    instances = []
    for reservation in response["Reservations"]:
        for inst in reservation["Instances"]:
            instances.append({
                "id": inst["InstanceId"],
                "type": inst["InstanceType"],
                "launch_time": str(inst["LaunchTime"])
            })
    return instances

def get_unused_volumes():
    """Find EBS volumes with no attachment"""
    response = ec2.describe_volumes(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    volumes = []
    for vol in response["Volumes"]:
        if not vol["Attachments"]:
            volumes.append({
                "id": vol["VolumeId"],
                "size_gb": vol["Size"],
                "type": vol["VolumeType"],
                "az": vol["AvailabilityZone"]
            })
    return volumes

def lambda_handler(event, context):
    print(f"=== Cost Optimizer Run: {datetime.now()} | DRY_RUN={DRY_RUN} ===")

    # 1. Stop idle EC2
    instances = get_tagged_instances()
    print(f"Found {len(instances)} tagged running instances")
    stopped = []
    if instances:
        ids = [i["id"] for i in instances]
        if not DRY_RUN:
            ec2.stop_instances(InstanceIds=ids)
        stopped = ids
        print(f"Stopped: {stopped}")
    else:
        print("No tagged instances to stop.")

    # 2. Report unused EBS (we only REPORT, never delete - safety)
    volumes = get_unused_volumes()
    print(f"Found {len(volumes)} unattached EBS volumes")
    for v in volumes:
        print(f"  Unused: {v['id']} | {v['size_gb']}GB | {v['type']}")

    # 3. Estimated savings - rough, based on on-demand pricing
    # t2.micro ~ $8.5/month, gp3 EBS ~ $0.08/GB/month
    est_savings = len(stopped) * 8.5 + sum(v["size_gb"] * 0.08 for v in volumes)

    return {
        "statusCode": 200,
        "stopped_instances": stopped,
        "unused_volumes": volumes,
        "estimated_monthly_savings_usd": round(est_savings, 2)
    }
