from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated
from sqlalchemy import select, update, delete
from ..database import SessionDep
from .models import Comment
from ..users.models import User
from .schemas import CommentRead, CommentCreate, CommentBase
from ..auth.depends import get_oauth_user, check_user_permission

router = APIRouter()

@router.post("/", response_model=CommentRead)
async def create_Comment(comment: CommentCreate, db: SessionDep, current_user: Annotated[User, Depends(get_oauth_user)]):
    comment_data = comment.model_dump()
    comment_data["author_id"] = current_user.id
    new_comment = Comment(**comment_data)
    db.add(new_comment)
    await db.commit()
    await db.refresh(new_comment)
    return new_comment

@router.get("/", response_model=list[CommentRead])
async def get_Comments(db: SessionDep, _: Annotated[User, Depends(get_oauth_user)]):
    comments = await db.execute(select(Comment))
    return comments.scalars().all()

@router.put("/{comment_id}", response_model=CommentRead)
async def edit_Comment(comment_id: int, comment_data: CommentBase, db:SessionDep, current_user: User = Depends(get_oauth_user)):
    result = await db.execute(select(Comment.author_id).where(Comment.id == comment_id))
    author_id = result.scalar_one_or_none()
    if author_id is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    await check_user_permission(author_id, current_user) 
    update_data = comment_data.model_dump(exclude_unset=True) 
    await db.execute(update(Comment).where(Comment.id == comment_id).values(**update_data))
    await db.commit()
    result =  await db.execute(select(Comment).where(Comment.id == comment_id))
    return result.scalar_one()

@router.delete("/{comment_id}")
async def delete_Comment(comment_id: int, db: SessionDep, current_user: User = Depends(get_oauth_user)):
    result = await db.execute(select(Comment.author_id).where(Comment.id == comment_id))
    author_id = result.scalar_one_or_none()
    if author_id is None:
        raise HTTPException(status_code=404, detail="Comment not found")
    await check_user_permission(author_id, current_user) 
    await db.execute(delete(Comment).where(Comment.id == comment_id))
    await db.commit()
    return {"message": f"Comment with id:{comment_id} was deleted"}