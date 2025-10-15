from fastapi import APIRouter
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import User
from .schemas import UserCreate, UserRead

router = APIRouter()

@router.post("/", response_model=UserRead)
async def create_user(user: UserCreate, db: SessionDep):
    new_user = User(**user.model_dump())
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.get("/", response_model=list[UserRead])
async def get_users(db: SessionDep):
    users = await db.execute(select(User))
    return users.scalars().all()

@router.put("/{user_id}", response_model=UserRead)
async def edit_user(user_id: int, user_data: UserCreate, db:SessionDep):
    await db.execute(update(User).where(User.id == user_id).values(**user_data.model_dump()))
    await db.commit()
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one()

@router.delete("/{user_id}")
async def delete_user(user_id: int, db: SessionDep):
    await db.execute(delete(User).where(User.id == user_id))
    await db.commit()
    return {"message": f"user with id:{user_id} was deleted"}