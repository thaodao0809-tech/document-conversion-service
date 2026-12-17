import json
import os
import uuid
from pathlib import Path
import boto3
from botocore.exceptions import ClientError
s3 = boto3.client("s3")
BUCKET = os.environ.get("BUCKET_NAME", "doc-conversion-24110056")
ALLOWED_EXTS = {".docx", ".xlsx"}
ALLOWED_TARGETS = {"pdf", "png", "jpg"}
def resp(status_code: int, payload: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }
def handle_upload(body: dict) -> dict:
    filename = (body.get("filename") or "").strip()
    target_format = (body.get("target_format") or "").strip().lower()
    ext = Path(filename).suffix.lower()
    if not filename or ext not in ALLOWED_EXTS:
        return resp(400, {"error": "Invalid filename. Only .docx and .xlsx are supported."})
    if target_format not in ALLOWED_TARGETS:
        return resp(400, {"error": "Invalid target_format. Use pdf, png, or jpg."})
    file_id = str(uuid.uuid4())
    s3_key = f"input/{target_format}/{file_id}/{Path(filename).name}"
    upload_url = s3.generate_presigned_url(
        ClientMethod="put_object",
        Params={"Bucket": BUCKET, "Key": s3_key},
        ExpiresIn=300,
    )
    s3.put_object(
        Bucket=BUCKET,
        Key=f"output/{file_id}/status.json",
        Body=json.dumps({
            "file_id": file_id,
            "status": "PROCESSING",
            "filename": Path(filename).name,
            "target_format": target_format,
        }).encode("utf-8"),
        ContentType="application/json",
    )
    return resp(200, {
        "file_id": file_id,
        "upload_url": upload_url,
        "expires_in": 300,
    })
def handle_result(file_id: str) -> dict:
    try:
        obj = s3.get_object(Bucket=BUCKET, Key=f"output/{file_id}/status.json")
        status_data = json.loads(obj["Body"].read().decode("utf-8"))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            return resp(404, {"error": "file_id not found"})
        raise
    status = status_data.get("status")
    if status != "COMPLETED":
        return resp(200, status_data)
    files = status_data.get("files", [])
    download_urls = [
        s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": BUCKET, "Key": k},
            ExpiresIn=300,
        )
        for k in files
    ]
    timing_ms = {}
    try:
        t_obj = s3.get_object(Bucket=BUCKET, Key=f"output/{file_id}/timing.json")
        timing_ms = json.loads(t_obj["Body"].read().decode("utf-8"))
    except ClientError:
        pass
    return resp(200, {
        "file_id": file_id,
        "status": "COMPLETED",
        "download_url": download_urls[0] if len(download_urls) == 1 else download_urls,
        "timing_ms": timing_ms,
    })
def handler(event, context):
    method = event.get("httpMethod") or event.get("requestContext", {}).get("http", {}).get("method", "")
    path = event.get("path") or event.get("rawPath", "")
    if method == "POST" and path.endswith("/upload"):
        body = json.loads(event.get("body") or "{}")
        return handle_upload(body)
    if method == "GET" and "/result/" in path:
        file_id = path.rstrip("/").split("/")[-1]
        return handle_result(file_id)
    return resp(404, {"error": "Route not found"})