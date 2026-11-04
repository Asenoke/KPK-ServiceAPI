from aiobotocore.session import get_session
from fastapi import UploadFile
from botocore.config import Config
from config import settings


class S3Storage:
    def __init__(self):
        self.bucket_name = settings.AWS_S3_BUCKET_NAME
        self.endpoint_url = settings.AWS_S3_ENDPOINT_URL
        self.access_key = settings.AWS_ACCESS_KEY_ID
        self.secret_key = settings.AWS_SECRET_ACCESS_KEY
        self.region = settings.AWS_REGION

    def get_client(self):
        session = get_session()
        return session.create_client(
            's3',
            region_name=self.region,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            endpoint_url=self.endpoint_url,
            config=Config(connect_timeout=30, read_timeout=30)
        )

    async def upload_file(self, file: UploadFile) -> str:
        s3_key = f"files/{file.filename}"
        content = await file.read()
        content_type = file.content_type or "application/octet-stream"

        async with self.get_client() as client:
            await client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=content,
                ContentType=content_type
            )
        return s3_key

    async def get_presigned_url(self, s3_key: str) -> str:
        if not s3_key:
            return None

        async with self.get_client() as client:
            url = client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': s3_key
                },
                ExpiresIn=settings.AWS_EXPIRATION
            )
            return url

    async def delete_file(self, s3_key: str) -> bool:
        if not s3_key:
            return False
        try:
            async with self.get_client() as client:
                await client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            return True
        except Exception as e:
            print(f"Ошибка удаления {s3_key}: {e}")
            return False


s3_storage = S3Storage()