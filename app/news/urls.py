from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import News
from ..comments.models import Comment
from .schemas import NewsCreate, NewsRead, NewsBase
from ..auth.depends import get_oauth_user, check_author_permission, check_user_permission
from ..users.models import User

router = APIRouter()

@router.post("/", response_model=NewsRead)
async def create_News(news: NewsBase, db: SessionDep, current_user: User = Depends(get_oauth_user)):
    await check_author_permission(current_user) 
    news_data = news.model_dump()
    news_data["author_id"] = current_user.id
    new_news = News(**news_data) 
    db.add(new_news)
    await db.commit()
    await db.refresh(new_news)
    return new_news

@router.get("/", response_model=list[NewsRead])
async def get_News(db: SessionDep, _: Annotated[User, Depends(get_oauth_user)]):
    news = await db.execute(select(News))
    return news.scalars().all()

@router.put("/{news_id}", response_model=NewsRead)
async def edit_News(news_id: int, news_data: NewsBase, db:SessionDep, current_user: User = Depends(get_oauth_user)):
    result = await db.execute(select(News.author_id).where(News.id == news_id))
    author_id = result.scalar_one_or_none()
    if author_id is None:
        raise HTTPException(status_code=404, detail="News not found")
    await check_user_permission(author_id, current_user) 
    update_data = news_data.model_dump(exclude_unset=True) 
    await db.execute(update(News).where(News.id == news_id).values(**update_data))
    await db.commit()
    result = await db.execute(select(News).where(News.id == news_id))
    return result.scalar_one()

@router.delete("/{news_id}")
async def delete_News(news_id: int, db: SessionDep, current_user: User = Depends(get_oauth_user)):
    result = await db.execute(select(News.author_id).where(News.id == news_id))
    author_id = result.scalar_one_or_none()
    if author_id is None:
        raise HTTPException(status_code=404, detail="News not found")
    await check_user_permission(author_id, current_user)
    await db.execute(delete(Comment).where(Comment.news_id == news_id))
    await db.execute(delete(News).where(News.id == news_id))
    await db.commit()
    return {"message": f"News with id:{news_id} was deleted"}