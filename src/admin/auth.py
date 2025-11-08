from fastapi import Request
from sqladmin.authentication import AuthenticationBackend
from starlette.responses import RedirectResponse

from src.core.db import AsyncSessionLocal
from src.services.auth_service import AuthService
from src.core.config import settings

class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        email = form.get("username")
        password = form.get("password")

        async with AsyncSessionLocal() as db:
            auth_service = AuthService(db)
            user = await auth_service.get_user_by_email(email)

            if not user or not user.is_superuser:
                return False
            
            if not auth_service.verify_password(password, user.hashed_password):
                return False

        request.session.update({"token": "admin_logged_in", "email": email})
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        return "token" in request.session

authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY)