from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):
    tracking_number: str
    product_id: int
    quantity: int = Field(gt=0)
    origin: str
    destination: str


class ShipmentResponse(BaseModel):
    id: int
    tracking_number: str
    product_id: int
    quantity: int
    origin: str
    destination: str
    status: str

    class Config:
        from_attributes = True