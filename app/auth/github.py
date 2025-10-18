from fastapi import APIRouter, Request, HTTPException, status
from ..database import SessionDep
from .models import Session as DBSession
from datetime import datetime, timezone, timedelta
from sqlalchemy import select
from .schemas import AccessToken
from .utils import create_refresh_token, create_access_token
from ..users.models import User as DBUser
from fastapi_sso.sso.github import GithubSSO 
import os
from dotenv import load_dotenv
load_dotenv()

github_router = APIRouter()

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")

sso = GithubSSO(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    redirect_uri="http://localhost:8000/auth/github/callback",
    allow_insecure_http=True,
)


@github_router.get("/")
async def auth_init():
    async with sso:
        return await sso.get_login_redirect()


@github_router.get("/callback")
async def auth_callback(request: Request, db: SessionDep):
    try:
        async with sso:
            github_user = await sso.verify_and_process(request)
    except:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    user = await db.execute(select(DBUser).where(DBUser.github_id == github_user.id))
    user = user.scalar_one_or_none()

    user_agent = request.headers.get('user-agent')
    client_ip = request.client.host

    if user:
        token = create_access_token(username=user.username, is_admin=user.is_admin, is_active=user.is_active, id=user.id)
        refresh_token = create_refresh_token()
        new_session = DBSession(user_id=user.id, user_agent=user_agent, ip_address=client_ip, token=refresh_token, expires_at=(datetime.now(timezone.utc) + timedelta(days=30)).replace(tzinfo=None))
        db.add(new_session)
        await db.commit()
        await db.refresh(new_session)
        return AccessToken(value=token, refresh_token=refresh_token)
    
    db_user = DBUser(
        username = github_user.display_name,
        github_id = github_user.id
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    token = create_access_token(username=db_user.username, is_admin=db_user.is_admin, is_active=db_user.is_active, id=db_user.id)
    refresh_token = create_refresh_token()
    new_session = DBSession(user_id=db_user.id, user_agent=user_agent, ip_address=client_ip, token=refresh_token, expires_at=(datetime.now(timezone.utc) + timedelta(days=30)).replace(tzinfo=None))
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return AccessToken(value=token, refresh_token=refresh_token)