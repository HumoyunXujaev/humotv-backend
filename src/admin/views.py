from fastapi import Request
from starlette.datastructures import UploadFile
from sqladmin import ModelView
from sqladmin.fields import FileField
from typing import Any
import httpx
import os
from sqlalchemy.orm import selectinload
from src.models.user import User, Profile
from src.models.media import Genre, Media, Movie, Series, Episode, VideoFile
from src.models.collection import Collection, UserFavorite
from src.models.history import WatchHistory
from src.services.upload_service import UploadService
from src.core.config import settings


class BaseMinIOUploadField(FileField):
    def format(self, value: Any) -> str:
        if not value:
            return "No file"
        if value.startswith("http://") or value.startswith("https://"):
            return value
        base_url = f"{settings.MINIO_EXTERNAL_URL}/{settings.MINIO_BUCKET_NAME}"
        return f"{base_url.rstrip('/')}/{value.lstrip('/')}"

class VideoUploadField(BaseMinIOUploadField):
    async def parse_file(self, file: UploadFile) -> str:
        upload_service = UploadService()
        try:
            file_data = await file.read()
            file_key = upload_service.upload_file(file, file_data, prefix="videos")
            return file_key
        except Exception as e:
            print(f"Upload failed: {e}")
            return ""

class PosterUploadField(BaseMinIOUploadField):
    async def parse_file(self, file: UploadFile) -> str:
        upload_service = UploadService()
        try:
            file_data = await file.read()
            file_key = upload_service.upload_file(file, file_data, prefix="posters")
            return file_key
        except Exception as e:
            print(f"Upload failed: {e}")
            return ""

async def _handle_file_upload(
    data: dict, field_name: str, prefix: str
) -> dict:
    if field_name in data and isinstance(data[field_name], UploadFile):
        file = data[field_name]
        if file and file.filename: 
            upload_service = UploadService()
            file_data = await file.read()
            file_key = upload_service.upload_file(file, file_data, prefix=prefix)
            data[field_name] = file_key
        else:
            del data[field_name]
    return data

class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.email, User.is_active, User.is_superuser, User.profiles]
    column_details_exclude_list = [User.hashed_password]
    icon = "fa-solid fa-user"
    
    column_selectin_list = [
        selectinload(User.profiles).selectinload(Profile.user)
    ]

class ProfileAdmin(ModelView, model=Profile):
    column_list = [Profile.id, Profile.name, Profile.user]
    icon = "fa-solid fa-user-circle"

    column_selectin_list = [Profile.user]
   
class GenreAdmin(ModelView, model=Genre):
    column_list = [Genre.id, Genre.name]
    icon = "fa-solid fa-tags"

class VideoFileAdmin(ModelView, model=VideoFile):
    name = "Video File"
    name_plural = "Video Files"
    column_list = [VideoFile.id, VideoFile.file_path, VideoFile.duration, VideoFile.resolution]
    
    form_overrides = {"file_path": VideoUploadField}
    icon = "fa-solid fa-file-video"

    async def insert_model(self, request: Request, data: dict) -> Any:
        data = await _handle_file_upload(data, "file_path", prefix="videos")
        return await super().insert_model(request, data)

    async def update_model(self, request: Request, pk: Any, data: dict) -> Any:
        data = await _handle_file_upload(data, "file_path", prefix="videos")
        return await super().update_model(request, pk, data)

class MovieAdmin(ModelView, model=Movie):
    name = "Movie"
    name_plural = "Movies"
    column_list = [Movie.id, Movie.title, Movie.release_year, Movie.media_type]
    form_excluded_columns = [
        Movie.id, Media.media_type,
        Movie.history_entries, Media.ts_vector
    ]
    form_overrides = {"poster_url": PosterUploadField}
    icon = "fa-solid fa-film"

    async def insert_model(self, request: Request, data: dict) -> Any:
        data = await _handle_file_upload(data, "poster_url", prefix="posters")
        return await super().insert_model(request, data)

    async def update_model(self, request: Request, pk: Any, data: dict) -> Any:
        data = await _handle_file_upload(data, "poster_url", prefix="posters")
        return await super().update_model(request, pk, data)

class SeriesAdmin(ModelView, model=Series):
    name = "Series"
    name_plural = "Series"
    column_list = [Series.id, Series.title, Series.release_year, Series.media_type, Series.episodes]
    form_excluded_columns = [
        Series.id, Media.media_type, 
        Series.history_entries, Media.ts_vector
    ]
    form_overrides = {"poster_url": PosterUploadField}
    icon = "fa-solid fa-tv"

    async def insert_model(self, request: Request, data: dict) -> Any:
        data = await _handle_file_upload(data, "poster_url", prefix="posters")
        return await super().insert_model(request, data)

    async def update_model(self, request: Request, pk: Any, data: dict) -> Any:
        data = await _handle_file_upload(data, "poster_url", prefix="posters")
        return await super().update_model(request, pk, data)


class EpisodeAdmin(ModelView, model=Episode):
    name = "Episode"
    name_plural = "Episodes"
    
    column_list = [
        Episode.id, 
        Episode.title, 
        Episode.series, 
        Episode.season_number, 
        Episode.episode_number,
        Episode.video_file 
    ]
    
    form_columns = [
        Episode.title,
        Episode.episode_number,
        Episode.season_number,
        Episode.description,
        Episode.series, 
        Episode.video_file, 
    ]
    # form_excluded_columns = [Episode.history_entries]
    icon = "fa-solid fa-list-ol"

   
    async def _handle_relationships(self, data: dict) -> dict:
        # 1. Обрабатываем связь с Series
        if "series" in data and data["series"]:
            data["series_id"] = int(data["series"])
            del data["series"] # Убираем, чтобы sqladmin не путался

        # 2. Обрабатываем связь с VideoFile
        if "video_file" in data and data["video_file"]:
            data["video_file_id"] = int(data["video_file"])
            del data["video_file"]
            
        return data

    async def insert_model(self, request: Request, data: dict) -> Any:
        data = await self._handle_relationships(data)
        return await super().insert_model(request, data)

    async def update_model(self, request: Request, pk: Any, data: dict) -> Any:
        data = await self._handle_relationships(data)
        return await super().update_model(request, pk, data)

class CollectionAdmin(ModelView, model=Collection):
    column_list = [Collection.id, Collection.name]
    icon = "fa-solid fa-layer-group"



class WatchHistoryAdmin(ModelView, model=WatchHistory):
    name = "Watch History"
    name_plural = "Watch Histories"
    column_list = [WatchHistory.profile, WatchHistory.media, WatchHistory.episode, WatchHistory.progress_seconds, WatchHistory.last_watched]
    can_create = False
    can_edit = True 
    can_delete = True
    icon = "fa-solid fa-history"

    column_selectin_list = [
        selectinload(WatchHistory.profile).selectinload(Profile.user),
        WatchHistory.media,
        WatchHistory.episode
    ]