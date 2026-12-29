from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

Status = Literal["pending", "paid", "shipped", "delivered", "cancelled"]

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)
    full_name: str

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str | None
    role: str
    created_at: datetime | None

class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderUpdate(BaseModel):
    quantity: int | None = Field(default=None, gt=0)
    status: Status | None = None

class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int
    product_id: int
    quantity: int
    status: str
    created_at: datetime | None

class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: str | None
    description: str | None
    price: float
    stock: int
    created_at: datetime | None