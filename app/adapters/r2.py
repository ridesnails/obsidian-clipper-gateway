from __future__ import annotations

from pathlib import Path

from config import CONFIG


async def upload_text(content: str, key: str, content_type: str = "text/html") -> str:
    # Local fallback keeps MVP runnable without R2 credentials.
    if not CONFIG.get("r2_access_key_id"):
        root = Path(CONFIG.get("local_snapshot_dir") or "data/snapshots")
        path = root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        base = CONFIG.get("local_snapshot_base_url") or ""
        return f"{base.rstrip('/')}/{key}" if base else str(path)

    import boto3
    endpoint = f"https://{CONFIG.get('r2_account_id')}.r2.cloudflarestorage.com"
    s3 = boto3.client("s3", endpoint_url=endpoint, aws_access_key_id=CONFIG.get("r2_access_key_id"), aws_secret_access_key=CONFIG.get("r2_secret_access_key"))
    bucket = CONFIG.get("r2_bucket_private")
    s3.put_object(Bucket=bucket, Key=key, Body=content.encode("utf-8"), ContentType=content_type)
    public = CONFIG.get("r2_public_domain")
    return f"{public.rstrip('/')}/{key}" if public else f"r2://{bucket}/{key}"
