from fastapi import APIRouter, Depends
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import User
from .schemas import UserCreate, UserRead
from ..auth.depends import check_user_permission, get_oauth_admin, get_oauth_user
from typing import Annotated

router = APIRouter()

@router.get("/", response_model=list[UserRead])
async def get_users(db: SessionDep, _: Annotated[User, Depends(get_oauth_admin)]):
    users = await db.execute(select(User))
    return users.scalars().all()

@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, db: SessionDep, current_user: User = Depends(get_oauth_user)):
    await check_user_permission(user_id, current_user)
    user = await db.execute(select(User).where(User.id == user_id))
    return user.scalar_one()

@router.put("/{user_id}", response_model=UserRead)
async def edit_user(user_id: int, user_data: UserCreate, db:SessionDep, current_user: User = Depends(get_oauth_user)):
    await check_user_permission(user_id, current_user)
    update_data = user_data.model_dump(exclude_unset=True)
    await db.execute(update(User).where(User.id == user_id).values(update_data))
    await db.commit()
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one()

@router.delete("/{user_id}")
async def delete_user(user_id: int, db: SessionDep, current_user: User = Depends(get_oauth_user)):
    await check_user_permission(user_id, current_user)
    await db.execute(delete(User).where(User.id == user_id))
    await db.commit()
    return {"message": f"user with id:{user_id} was deleted"}