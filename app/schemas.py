from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Book title")
    author: str = Field(..., min_length=1, max_length=100, description="Book author")
    description: Optional[str] = Field(None, max_length=1000, description="Book description")
    price: float = Field(..., gt=0, description="Book price must be positive")
    isbn: str = Field(..., min_length=10, max_length=13, description="ISBN number")

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[float] = Field(None, gt=0)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)

class Book(BookBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
