from fastapi import FastAPI
from sqladmin import Admin
from src.core.db import engine
from src.admin.auth import authentication_backend
from src.admin.views import (
    UserAdmin, ProfileAdmin, GenreAdmin, VideoFileAdmin,
    MovieAdmin, SeriesAdmin, EpisodeAdmin, CollectionAdmin,
    WatchHistoryAdmin 
)

def init_admin(app: FastAPI):
    admin = Admin(app=app, engine=engine, authentication_backend=authentication_backend)
    
    admin.add_view(UserAdmin)
    admin.add_view(ProfileAdmin)
    admin.add_view(GenreAdmin)
    admin.add_view(VideoFileAdmin)
    admin.add_view(MovieAdmin)
    admin.add_view(SeriesAdmin)
    admin.add_view(EpisodeAdmin)
    admin.add_view(CollectionAdmin)
    admin.add_view(WatchHistoryAdmin) 