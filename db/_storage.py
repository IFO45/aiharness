import os
import boto3
from botocore.config import Config

s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("STORAGE_ENDPOINT_URL"),
    aws_access_key_id=os.getenv("STORAGE_ACCESS_KEY"),
    aws_secret_access_key=os.getenv("STORAGE_SECRET_KEY"),
    config=Config(connect_timeout=5, read_timeout=10, retries={"max_attempts": 1}),
)
BUCKET = os.getenv("STORAGE_BUCKET", "agent-artifacts")

def upload_files(run_id: str, files: dict[str, str]) -> list[str]:
    if not os.getenv("STORAGE_ENDPOINT_URL"):
        return []
    uploaded_keys = []
    for path, content in files.items():
        key = f"{run_id}/{path.lstrip('/')}"
        s3.put_object(Bucket=BUCKET, Key=key, Body=content.encode("utf-8"))
        uploaded_keys.append(key)
    return uploaded_keys