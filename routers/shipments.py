from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.shipment_schema import ShipmentCreate
from services.logistic_service import LogisticService

router = APIRouter()


@router.post("/")
def create_shipment(
    shipment_data: ShipmentCreate,
    db: Session = Depends(get_db)
):
    return LogisticService.create_shipment(db, shipment_data)


@router.get("/track/{tracking_number}")
def track_shipment(
    tracking_number: str,
    db: Session = Depends(get_db)
):
    return LogisticService.track_shipment(db, tracking_number)


@router.put("/status/{tracking_number}")
def update_shipment_status(
    tracking_number: str,
    new_status: str,
    db: Session = Depends(get_db)
):
    return LogisticService.update_shipment_status(
        db, tracking_number, new_status
    )