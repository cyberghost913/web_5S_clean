from pydantic import BaseModel, ConfigDict
from typing import Any, Dict, List
from fastapi import UploadFile

class NewsBase(BaseModel):
    header: str
    content: Dict[str, Any] | List[Any] | str
    author_id: int
    cover: UploadFile | None = None

class NewsCreate(NewsBase):
    pass 

class NewsRead(NewsBase):
    id: int
    model_config = ConfigDict(from_attributes=True)