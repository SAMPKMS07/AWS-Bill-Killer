# AWS Cloud Cost Optimizer — aws-bill-killer

Automated serverless tool to reduce AWS bills by stopping idle EC2 instances and detecting unused EBS volumes.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![AWS](https://img.shields.io/badge/AWS-Lambda%20%7C%20EventBridge%20%7C%20EC2-orange)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Problem

AWS bills increase silently because:
- EC2 instances are left running after labs / testing
- EBS volumes remain after instance termination
- No one remembers to clean them manually

This project automates that cleanup safely.

## Architecture

EventBridge (Daily 9 AM)
        ↓
Lambda (Python 3.12 + Boto3)
        ↓
┌──────────────────┬──────────────────┐
│ EC2 Scan         │ EBS Scan         │
│ Tag AutoStop=True│ status=available │
│ + running        │ + no attachments │
└──────────────────┴──────────────────┘
        ↓
CloudWatch Logs

## How It Works

1. **EventBridge Scheduler** triggers Lambda daily at 9 AM
2. **Lambda** scans EC2 instances with Tag `AutoStop=True` and in `running` state
3. Those instances are **stopped** automatically
4. **Lambda** scans EBS volumes with `status=available` and no attachments
5. Unused volumes are **REPORTED only** — never auto-deleted (safety)
6. All actions are logged in **CloudWatch Logs**

## Safety Features

- ✅ Only instances with Tag `AutoStop=True` are stopped
- ✅ No `TerminateInstances` / `DeleteVolume` permission in IAM
- ✅ `DRY_RUN=true` mode — logs what *would* happen without stopping anything
- ✅ EBS is report-only, manual delete after verification
- ✅ Least-privilege IAM policy

## Project Structure

aws-bill-killer/
├── lambda_function.py   # Main Lambda code
├── iam-policy.json      # Least-privilege IAM policy
└── README.md

## Setup

### 1. Create Lambda Function
- AWS Console → Lambda → Create Function
- Runtime: Python 3.12
- Paste code from `lambda_function.py`

### 2. Attach IAM Policy
- IAM → Create Policy → Paste `iam-policy.json`
- Attach to Lambda execution role

### 3. Set Environment Variable
DRY_RUN = true   # for first test
DRY_RUN = false  # for real run

### 4. Create EventBridge Rule
- EventBridge → Rules → Create Rule
- Schedule: `rate(1 day)` or Cron `0 9 * * ? *`
- Target: Your Lambda function

### 5. Tag Test EC2 Instance
Key   : AutoStop
Value : True

### 6. Check CloudWatch Logs
Lambda → Monitor → View CloudWatch Logs

## Services Used

| Service | Use |
| --- | --- |
| Lambda | Serverless compute |
| EventBridge | Daily scheduler |
| EC2 | Tag-based filtering, StopInstances |
| EBS | Unused volume detection |
| CloudWatch | Logging |
| IAM | Least-privilege role |

## Sample Output

### Real Run
=== Cost Optimizer Run: 2026-11-28 09:00:01 | DRY_RUN=false ===
Found 2 tagged running instances
Stopped: ['i-0a1b2c3d4e5f67890', 'i-0a1b2c3d4e5f67891']
Found 2 unattached EBS volumes
  Unused: vol-0a1b2c3d4e5f67890 | 20GB | gp3
  Unused: vol-0a1b2c3d4e5f67891 | 30GB | gp3
Estimated Monthly Savings: $21.00

### Dry Run
=== Cost Optimizer Run: 2026-11-28 09:00:01 | DRY_RUN=true ===
Found 1 tagged running instances
Stopped: ['i-0a1b2c3d4e5f67890']
Found 0 unattached EBS volumes
Estimated Monthly Savings: $8.50

> Note: IDs above are sample format. Real run shows real `i-xxxx` / `vol-xxxx` IDs.

## Estimated Savings Logic

- EC2 `t2.micro` ≈ $8.50/month per instance
- EBS `gp3` ≈ $0.08/GB/month
- Formula: `(stopped_instances × 8.5) + (unused_EBS_GB × 0.08)`

## Future Improvements

- [ ] CloudWatch CPU check (< 5% for 7 days) instead of only tag-based
- [ ] SNS email alert with daily report
- [ ] S3 report export
- [ ] Terraform / SAM deployment
- [ ] Slack notification

## Author

**Nune Sampath Yadav**
B.Tech CSE (AI & ML) — Marwadi University, Rajkot
GitHub: github.com/SAMPKMS07

## License

MIT License

