from ..database import Base
from sqlalchemy import Column, Integer, String, DateTime, Boolean, LargeBinary
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String, unique=True)
    date = Column(DateTime)
    is_author = Column(Boolean)
    ava = Column(LargeBinary)
    news = relationship("News", back_populates="author")
    comments = relationship("Comment", back_populates="author")