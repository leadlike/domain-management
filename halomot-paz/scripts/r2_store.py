"""Stockage de l'état dans Cloudflare R2 (API compatible S3), hors du préfixe public/."""
import os
from pathlib import Path


class R2Store:
    def __init__(self, client, bucket: str):
        self.client = client
        self.bucket = bucket

    @classmethod
    def from_env(cls) -> "R2Store":
        import boto3  # import tardif : inutile pour les tests

        account = os.environ["R2_ACCOUNT_ID"]
        client = boto3.client(
            "s3",
            endpoint_url=f"https://{account}.r2.cloudflarestorage.com",
            aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
            aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"],
            region_name="auto",
        )
        return cls(client, os.environ["R2_BUCKET"])

    def list_keys(self, prefix: str) -> list[str]:
        keys: list[str] = []
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix):
            keys.extend(obj["Key"] for obj in page.get("Contents", []))
        return keys

    def download(self, key: str, dest: Path) -> Path:
        dest.parent.mkdir(parents=True, exist_ok=True)
        self.client.download_file(self.bucket, key, str(dest))
        return dest

    def upload_state(self, src: Path, key: str) -> None:
        # Garde-fou : l'état ne doit jamais atterrir dans la zone publique.
        if key.startswith("public/"):
            raise ValueError("Refus : l'état ne peut pas être écrit sous public/.")
        self.client.upload_file(
            str(src), self.bucket, key, ExtraArgs={"ContentType": "application/json"}
        )
