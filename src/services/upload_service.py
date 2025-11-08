from minio import Minio
from src.core.config import settings
import io
import uuid
from fastapi import UploadFile
import mimetypes

class UploadService:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False 
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME

    def upload_file(self, file: UploadFile, file_data: bytes, prefix: str = "media") -> str:
        try:
            file_size = len(file_data)
            file_extension = ""
            if "." in file.filename:
                file_extension = file.filename.split(".")[-1]
            
            file_key = f"{prefix}/{uuid.uuid4()}.{file_extension}"
            
            content_type = file.content_type
            if not content_type or content_type == "application/octet-stream":
                content_type = mimetypes.guess_type(file.filename)[0] or "application/octet-stream"

            self.client.put_object(
                bucket_name=self.bucket_name,
                object_name=file_key,
                data=io.BytesIO(file_data), 
                length=file_size,
                content_type=content_type
            )
            
            return file_key
        except Exception as e:
            print(f"Error uploading to MinIO: {e}")
            raise