import json
import os
import shutil
import subprocess
import time
import urllib.parse
from pathlib import Path
import boto3
s3 = boto3.client("s3")
DEFAULT_BUCKET = os.environ.get(
    "BUCKET_NAME",
    "doc-conversion-24110056"
)
ALLOWED_EXTS = {".docx", ".xlsx"}
ALLOWED_TARGETS = {"pdf", "png", "jpg"}
def run_cmd(cmd: list[str]) -> None:
    proc = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed ({proc.returncode}): "
            f"{' '.join(cmd)}\nSTDERR: {proc.stderr}"
        )
def extract_s3_records(body: dict) -> list:
    """
    Extract S3 event records from an SQS message body.
    Supports direct S3 notifications and SNS-wrapped notifications.
    """
    if body.get("Event") == "s3:TestEvent":
        return []
    if "Message" in body:
        message = body["Message"]

        if isinstance(message, str):
            message = json.loads(message)
        body = message
    if body.get("Event") == "s3:TestEvent":
        return []
    records = body.get("Records", [])
    if records:
        return records
    if "s3" in body:
        return [body]
    raise ValueError("No valid S3 event records found in SQS message.")
def get_s3_object_info(record: dict) -> tuple[str, str]:
    bucket = record["s3"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(
        record["s3"]["object"]["key"]
    )
    return bucket, key
def get_file_id_from_key(key: str) -> str:
    parts = key.split("/", 3)
    if len(parts) != 4 or parts[0] != "input":
        raise ValueError(f"Invalid S3 key format: {key}")
    return parts[2]
def mark_file_failed(
    bucket: str,
    key: str,
    error: str
) -> None:
    """
    Update the file status to FAILED when conversion fails.
    """
    parts = key.split("/", 3)

    if len(parts) != 4 or parts[0] != "input":
        raise ValueError(f"Invalid S3 key format: {key}")
    file_id = parts[2]
    status = {
        "file_id": file_id,
        "status": "FAILED",
        "error": error,
        "source_key": key,
    }
    s3.put_object(
        Bucket=bucket,
        Key=f"output/{file_id}/status.json",
        Body=json.dumps(status).encode("utf-8"),
        ContentType="application/json",
    )
    print(json.dumps({
        "event": "CONVERSION_FAILED",
        "file_id": file_id,
        "error": error,
    }))
def convert_document(
    input_path: Path,
    out_dir: Path,
    target_format: str
) -> list[Path]:
    profile_dir = out_dir / "lo_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    run_cmd([
        "libreoffice",
        "--headless",
        "--nologo",
        "--nofirststartwizard",
        f"-env:UserInstallation=file://{profile_dir}",
        "--convert-to",
        "pdf",
        "--outdir",
        str(out_dir),
        str(input_path),
    ])
    pdf_files = list(out_dir.glob("*.pdf"))
    if not pdf_files:
        raise RuntimeError(
            "LibreOffice finished without producing a PDF file. "
            "The input may be corrupt or unsupported."
        )
    pdf_path = pdf_files[0]
    if target_format == "pdf":
        return [pdf_path]
    img_prefix = out_dir / "page"
    fmt_flag = (
        "-png" if target_format == "png" else "-jpeg"
    )
    run_cmd([
        "pdftoppm",
        fmt_flag,
        "-r",
        "150",
        str(pdf_path),
        str(img_prefix),
    ])
    ext = "png" if target_format == "png" else "jpg"
    images = sorted(
        out_dir.glob(f"page-*.{ext}")
    )
    if not images:
        raise RuntimeError(
            "pdftoppm produced no image pages."
        )
    return images
def process_s3_object(bucket: str, key: str) -> dict:
    parts = key.split("/", 3)
    if len(parts) != 4 or parts[0] != "input":
        raise ValueError(f"Invalid S3 key format: {key}")
    target_format = parts[1].lower()
    file_id = parts[2]
    filename = parts[3]
    ext = Path(filename).suffix.lower()
    if target_format not in ALLOWED_TARGETS:
        raise ValueError(
            f"Unsupported target_format: {target_format}"
        )
    if ext not in ALLOWED_EXTS:
        raise ValueError(
            f"Unsupported file extension: {ext}"
        )
    if not filename or Path(filename).name != filename:
        raise ValueError("Invalid input filename.")
    work_dir = Path(f"/tmp/{file_id}")
    in_dir = work_dir / "in"
    out_dir = work_dir / "out"
    try:
        shutil.rmtree(work_dir, ignore_errors=True)
        in_dir.mkdir(parents=True, exist_ok=True)
        out_dir.mkdir(parents=True, exist_ok=True)
        local_input = in_dir / filename
        t0 = time.perf_counter()
        s3.download_file(
            bucket,
            key,
            str(local_input)
        )
        t_download = round(
            (time.perf_counter() - t0) * 1000
        )
        if local_input.stat().st_size == 0:
            raise ValueError("Empty file (0 bytes).")
        t1 = time.perf_counter()
        outputs = convert_document(
            local_input,
            out_dir,
            target_format
        )
        t_convert = round(
            (time.perf_counter() - t1) * 1000
        )
        t2 = time.perf_counter()
        uploaded_keys = []
        for out_file in outputs:
            out_key = (
                f"output/{file_id}/{out_file.name}"
            )
            s3.upload_file(
                str(out_file),
                bucket,
                out_key
            )
            uploaded_keys.append(out_key)
        t_upload = round(
            (time.perf_counter() - t2) * 1000
        )
        timing = {
            "download": t_download,
            "convert": t_convert,
            "upload": t_upload,
        }
        s3.put_object(
            Bucket=bucket,
            Key=f"output/{file_id}/timing.json",
            Body=json.dumps(timing).encode("utf-8"),
            ContentType="application/json",
        )
        s3.put_object(
            Bucket=bucket,
            Key=f"output/{file_id}/status.json",
            Body=json.dumps({
                "file_id": file_id,
                "status": "COMPLETED",
                "target_format": target_format,
                "files": uploaded_keys,
            }).encode("utf-8"),
            ContentType="application/json",
        )
        print(json.dumps({
            "event": "CONVERSION_OK",
            "file_id": file_id,
            "timing_ms": timing,
        }))
        return {
            "file_id": file_id,
            "files": uploaded_keys,
            "timing_ms": timing,
        }
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)
def handler(event, context):
    """
    Main worker:
    SQS message -> S3 event -> document conversion.
    """
    for record in event.get("Records", []):
        body = json.loads(record["body"])
        s3_records = extract_s3_records(body)
        for s3_record in s3_records:
            bucket, key = get_s3_object_info(s3_record)
            print(json.dumps({
                "event": "CONVERSION_STARTED",
                "bucket": bucket,
                "key": key,
            }))
            try:
                process_s3_object(bucket, key)
            except Exception as exc:
                error_message = str(exc)
                try:
                    mark_file_failed(
                        bucket,
                        key,
                        error_message
                    )
                except Exception as status_exc:
                    print(json.dumps({
                        "event": "STATUS_UPDATE_ERROR",
                        "key": key,
                        "error": str(status_exc),
                    }))
                print(json.dumps({
                    "event": "CONVERSION_FAILED",
                    "key": key,
                    "error": error_message,
                }))
                raise
    return {"status": "ok"}
def dlq_handler(event, context):
    """
    DLQ handler:
    Read failed SQS messages and mark their files as FAILED in S3.
    """
    for record in event.get("Records", []):
        message_id = record.get("messageId", "")
        try:
            body = json.loads(record["body"])
            if body.get("file_id"):
                file_id = body["file_id"]
                bucket = body.get(
                    "bucket",
                    DEFAULT_BUCKET
                )
                source_key = body.get("key", "")
                error_message = body.get(
                    "error",
                    "Message moved to Dead Letter Queue."
                )
                status = {
                    "file_id": file_id,
                    "status": "FAILED",
                    "error": error_message,
                    "source_key": source_key,
                    "message_id": message_id,
                }
                s3.put_object(
                    Bucket=bucket,
                    Key=f"output/{file_id}/status.json",
                    Body=json.dumps(status).encode("utf-8"),
                    ContentType="application/json",
                )
                print(json.dumps({
                    "event": "DLQ_MESSAGE_PROCESSED",
                    "file_id": file_id,
                    "message_id": message_id,
                }))
            else:
                s3_records = extract_s3_records(body)
                for s3_record in s3_records:
                    bucket, source_key = get_s3_object_info(
                        s3_record
                    )
                    file_id = get_file_id_from_key(
                        source_key
                    )
                    error_message = (
                        "Message moved to Dead Letter Queue "
                        "after repeated processing failures."
                    )
                    status = {
                        "file_id": file_id,
                        "status": "FAILED",
                        "error": error_message,
                        "source_key": source_key,
                        "message_id": message_id,
                    }
                    s3.put_object(
                        Bucket=bucket,
                        Key=f"output/{file_id}/status.json",
                        Body=json.dumps(status).encode("utf-8"),
                        ContentType="application/json",
                    )
                    print(json.dumps({
                        "event": "DLQ_MESSAGE_PROCESSED",
                        "file_id": file_id,
                        "message_id": message_id,
                    }))
        except Exception as exc:
            print(json.dumps({
                "event": "DLQ_HANDLER_ERROR",
                "message_id": message_id,
                "error": str(exc),
            }))
            raise
    return {"status": "ok"}