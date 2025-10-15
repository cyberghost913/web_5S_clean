from pydantic import BaseModel, ConfigDict
from fastapi import UploadFile

class UserBase(BaseModel):
    name: str
    email: str
    is_author: bool | None = False
    ava: UploadFile | None = None

class UserCreate(UserBase):
    pass

class UserRead(UserBase):
    id: int
    model_config = ConfigDict(from_attributes=True)