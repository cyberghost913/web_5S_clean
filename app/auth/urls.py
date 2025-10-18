from fastapi import APIRouter, Depends, Request
from .schemas import User, TokenPayload, RefreshTokenRequest, SessionInfo
from .models import Session as DBSession
from ..users.models import User as DBUser
from .security import ACCESS_TOKEN_LIFETIME, TOKEN_SECRET, TOKEN_ALGORITHM, validate_credentials
from datetime import datetime, timezone, timedelta
from fastapi.encoders import jsonable_encoder
from typing import Annotated
from fastapi.security import OAuth2PasswordRequestForm
from .schemas import AccessToken
from ..database import SessionDep
from sqlalchemy import select
from .depends import get_oauth_user
from .models import Session
from fastapi import status, HTTPException
import jwt
from .utils import hash_password, create_refresh_token

router = APIRouter()


def create_access_token(username: str, is_admin: bool, is_active: bool, id: int) -> str:
    payload = TokenPayload(
        username=username,
        is_admin=is_admin,
        is_active=is_active,
        id=id,
        iat=datetime.now(timezone.utc),
        exp=datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_LIFETIME)
    )
    payload_dict = payload.model_dump(mode='json')
    return jwt.encode(jsonable_encoder(payload_dict), TOKEN_SECRET, algorithm=TOKEN_ALGORITHM)

@router.post("/login")
async def init_session(request: Request, db: SessionDep, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]) -> AccessToken:
    result = await db.execute(select(DBUser).where(DBUser.username == form_data.username))
    user = result.scalar_one_or_none()
    user_agent = request.headers.get('user-agent')
    client_ip = request.client.host
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    if not validate_credentials(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    token = create_access_token(username=user.username, is_admin=user.is_admin, is_active=user.is_active, id=user.id)
    refresh_token = create_refresh_token()
    db_session = DBSession(user_id=user.id, user_agent=user_agent, ip_address=client_ip, token=refresh_token, expires_at=(datetime.now(timezone.utc) + timedelta(days=30)).replace(tzinfo=None))
    db.add(db_session)
    await db.commit()
    await db.refresh(db_session)
    return AccessToken(value=token, refresh_token=refresh_token)

@router.post("/refresh")
async def refresh_token(request: Request, db: SessionDep, token_request: RefreshTokenRequest) -> AccessToken:
    db_session = await db.execute(select(DBSession).where(DBSession.token == token_request.refresh_token))
    db_session = db_session.scalar_one_or_none()
    if not db_session or db_session.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    user = await db.execute(select(DBUser).where(DBUser.id == db_session.user_id))
    user = user.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    
    await db.delete(db_session)

    user_agent = request.headers.get('user-agent')
    client_ip = request.client.host
    token = create_access_token(username=user.username, is_admin=user.is_admin, is_active=user.is_active, id=user.id)
    refresh_token = create_refresh_token()
    new_session = DBSession(user_id=user.id, user_agent=user_agent, ip_address=client_ip, token=refresh_token, expires_at=(datetime.now(timezone.utc) + timedelta(days=30)).replace(tzinfo=None))
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return AccessToken(value=token, refresh_token=refresh_token)

@router.post("/logout")
async def logout(db: SessionDep, request: RefreshTokenRequest):
    db_session = await db.execute(select(DBSession).where(DBSession.token == request.refresh_token))
    db_session = db_session.scalar_one_or_none()
    if not db_session:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")
    await db.delete(db_session)
    await db.commit()
    return {
        "detail": "Logged out"
    }

@router.post("/register")
async def register_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: SessionDep) -> User:
    existing_user = await db.execute(select(DBUser).where(DBUser.username == form_data.username))
    existing_user = existing_user.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists")
    
    db_user = DBUser(
        username=form_data.username, 
        password=hash_password(form_data.password)
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    return User(
        id=db_user.id,
        username=db_user.username,
        is_active=db_user.is_active,
        is_admin=db_user.is_admin
    )

@router.get("/sessions", response_model=list[SessionInfo])
async def get_sessions(user: Annotated[User, Depends(get_oauth_user)], db: SessionDep):
    result = await db.execute(select(Session).where(Session.user_id == user.id))
    return result.scalars().all()