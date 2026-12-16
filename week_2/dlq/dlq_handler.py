import json
import os
import urllib.parse
from datetime import datetime, timezone
import boto3
s3 = boto3.client("s3")
DEFAULT_BUCKET = os.environ.get("BUCKET_NAME", "doc-conversion-24110056")
def handler(event, context):
    for record in event.get("Records", []):
        body = json.loads(record["body"])
        for s3_rec in body.get("Records", []):
            bucket = s3_rec["s3"]["bucket"]["name"]
            key = urllib.parse.unquote_plus(s3_rec["s3"]["object"]["key"])
            parts = key.split("/", 3)
            if len(parts) < 4 or parts[0] != "input":
                continue
            target_format = parts[1].lower()
            file_id = parts[2]
            filename = parts[3]
            s3.put_object(
                Bucket=bucket,
                Key=f"output/{file_id}/status.json",
                Body=json.dumps({
                    "file_id": file_id,
                    "status": "FAILED",
                    "filename": filename,
                    "target_format": target_format,
                    "error": "Conversion failed after max retries and moved to DLQ.",
                    "failed_at": datetime.now(timezone.utc).isoformat(),
                }).encode("utf-8"),
                ContentType="application/json",
            )
            print(json.dumps({"event": "DLQ_RECORDED", "file_id": file_id, "key": key}))
    return {"status": "ok"}