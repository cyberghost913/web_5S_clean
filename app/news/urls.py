from fastapi import APIRouter
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import News
from ..comments.models import Comment
from .schemas import NewsCreate, NewsRead

router = APIRouter()

@router.post("/", response_model=NewsRead)
async def create_News(news: NewsCreate, db: SessionDep):
    new_news = News(**news.model_dump())
    db.add(new_news)
    await db.commit()
    await db.refresh(new_news)
    return new_news

@router.get("/", response_model=list[NewsRead])
async def get_News(db: SessionDep):
    news = await db.execute(select(News))
    return news.scalars().all()

@router.put("/{news_id}", response_model=NewsRead)
async def edit_News(news_id: int, news_data: NewsCreate, db:SessionDep):
    await db.execute(update(News).where(News.id == news_id).values(**news_data.model_dump()))
    await db.commit()
    result = await db.execute(select(News).where(News.id == news_id))
    return result.scalar_one()

@router.delete("/{news_id}")
async def delete_News(news_id: int, db: SessionDep):
    await db.execute(delete(Comment).where(Comment.news_id == news_id))
    await db.execute(delete(News).where(News.id == news_id))
    await db.commit()
    return {"message": f"News with id:{news_id} was deleted"}