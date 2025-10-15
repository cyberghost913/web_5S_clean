from fastapi import APIRouter
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import Comment
from .schemas import CommentRead, CommentCreate

router = APIRouter()

@router.post("/", response_model=CommentRead)
async def create_Comment(comment: CommentCreate, db: SessionDep):
    new_comment = Comment(**comment.model_dump())
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment

@router.get("/", response_model=list[CommentRead])
async def get_Comments(db: SessionDep):
    comments = await db.execute(select(Comment))
    return comments.scalars().all()

@router.put("/{comment_id}", response_model=CommentRead)
async def edit_Comment(comment_id: int, comment_data: CommentCreate, db:SessionDep):
    await db.execute(update(Comment).where(Comment.id == comment_id).values(**comment_data.model_dump()))
    await db.commit()
    result =  await db.execute(select(Comment).where(Comment.id == comment_id))
    return result.scalar_one()

@router.delete("/{comment_id}")
async def delete_Comment(comment_id: int, db: SessionDep):
    await db.execute(delete(Comment).where(Comment.id == comment_id))
    await db.commit()
    return {"message": f"Comment with id:{comment_id} was deleted"}