$ErrorActionPreference = "Stop"
$Region = "us-east-1"
$Bucket = "doc-conversion-24110056"
$DlqQueue = "doc-conversion-dlq-24110056"

Write-Host "1. Validate CloudFormation template..."
aws cloudformation validate-template `
  --region $Region `
  --template-body file://week_3/infra/template.yaml

Write-Host "2. Apply S3 DenyInsecureTransport bucket policy..."
$BucketPolicy = @"
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::$Bucket",
        "arn:aws:s3:::$Bucket/*"
      ],
      "Condition": {
        "Bool": {
          "aws:SecureTransport": "false"
        }
      }
    }
  ]
}
"@
$PolicyFile = Join-Path $env:TEMP "s3-tls-policy.json"
$BucketPolicy | Out-File -FilePath $PolicyFile -Encoding ascii
aws s3api put-bucket-policy --region $Region --bucket $Bucket --policy "file://$PolicyFile"
Remove-Item $PolicyFile -Force

Write-Host "3. Create/Update CloudWatch Dashboard..."
aws cloudwatch put-dashboard `
  --region $Region `
  --dashboard-name "doc-conversion-week3-dashboard" `
  --dashboard-body file://week_3/monitoring/dashboard.json

Write-Host "4. Create/Update CloudWatch Alarms..."
aws cloudwatch put-metric-alarm `
  --region $Region `
  --alarm-name "doc-conversion-dlq-messages-alarm" `
  --alarm-description "Trigger when at least 1 message arrives in DLQ" `
  --namespace "AWS/SQS" `
  --metric-name "ApproximateNumberOfMessagesVisible" `
  --dimensions "Name=QueueName,Value=$DlqQueue" `
  --statistic Maximum `
  --period 60 `
  --evaluation-periods 1 `
  --threshold 1 `
  --comparison-operator GreaterThanOrEqualToThreshold `
  --treat-missing-data notBreaching

aws cloudwatch put-metric-alarm `
  --region $Region `
  --alarm-name "doc-converter-worker-errors-alarm" `
  --alarm-description "Trigger when doc-converter-worker reports >= 1 error in 5 minutes" `
  --namespace "AWS/Lambda" `
  --metric-name "Errors" `
  --dimensions "Name=FunctionName,Value=doc-converter-worker" `
  --statistic Sum `
  --period 300 `
  --evaluation-periods 1 `
  --threshold 1 `
  --comparison-operator GreaterThanOrEqualToThreshold `
  --treat-missing-data notBreaching

Write-Host "Done."
