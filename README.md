# AWS Cloud Cost Optimizer - aws-bill-killer

Automated serverless tool to reduce AWS bills by stopping idle EC2 and detecting unused EBS.

![Architecture](architecture.png)

### Services Used:
- Lambda (Python 3.12, boto3)
- EventBridge (Daily Scheduler)
- EC2 Tag-based Filtering
- EBS Volume Scan
- CloudWatch Logs

### How it works:
EventBridge -> Lambda (rate 1 day) -> Scans EC2 with Tag AutoStop=True -> Stops them + Reports unused EBS
