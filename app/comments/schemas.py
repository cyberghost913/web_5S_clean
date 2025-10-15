from pydantic import BaseModel

class CommentBase(BaseModel):
    text: str
    news_id: int
    author_id: int

class CommentCreate(CommentBase):
    pass 

class CommentRead(CommentBase):
    id: int