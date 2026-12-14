from pydantic import BaseModel
from datetime import datetime


class ProductCreate(BaseModel):
    sku: str
    name: str
    category: str
    quantity: int = 0
    max_temperature: float
    expiry_date: datetime