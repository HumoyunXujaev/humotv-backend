from fastapi import Request, HTTPException, status
from fastapi.responses import StreamingResponse
from minio import Minio
from src.core.config import settings
from src.models.media import VideoFile
import io

class StreamingService:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=False
        )
        self.bucket_name = settings.MINIO_BUCKET_NAME

    def get_file_stats(self, video_file: VideoFile):
        try:
            stats = self.client.stat_object(self.bucket_name, video_file.file_path)
            return stats
        except Exception as e:
            print(f"File not found in MinIO: {e}")
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video file not found")

    async def stream_video(self, video_file: VideoFile, request: Request):
        file_stats = self.get_file_stats(video_file)
        file_size = file_stats.size
        
        range_header = request.headers.get("Range")
        
        headers = {
            "Content-Type": file_stats.content_type or "video/mp4",
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
            "Connection": "keep-alive",
        }

        if range_header:
            start_str, end_str = range_header.replace("bytes=", "").split("-")
            start = int(start_str)
            end = int(end_str) if end_str else file_size - 1
            length = end - start + 1
            
            if start >= file_size or end >= file_size or length < 0:
                raise HTTPException(status.HTTP_416_REQUESTED_RANGE_NOT_SATISFIABLE)

            headers.update({
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Content-Length": str(length),
            })
            
            return StreamingResponse(
                self.iter_file_range(video_file.file_path, start, length),
                status_code=status.HTTP_206_PARTIAL_CONTENT,
                headers=headers,
            )
        
        return StreamingResponse(
            self.iter_file_range(video_file.file_path, 0, file_size),
            status_code=status.HTTP_200_OK,
            headers=headers,
        )

    def iter_file_range(self, file_path: str, offset: int, length: int):
        try:
            response = self.client.get_object(
                self.bucket_name,
                file_path,
                offset=offset,
                length=length
            )
            for data in response.stream(32 * 1024):
                yield data
        finally:
            response.close()
            response.release_conn()