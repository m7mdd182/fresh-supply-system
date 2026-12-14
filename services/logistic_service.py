from sqlalchemy.orm import Session
from fastapi import HTTPException

from models.product import ProductModel
from models.shipment import ShipmentModel
from schemas.shipment_schema import ShipmentCreate


class LogisticService:

    @staticmethod
    def create_shipment(db: Session, shipment_data: ShipmentCreate):

        product = db.query(ProductModel).filter(
            ProductModel.id == shipment_data.product_id
        ).first()

        if not product:
            raise HTTPException(
                status_code=404,
                detail="المنتج غير موجود"
            )

        if shipment_data.quantity > product.quantity:
            raise HTTPException(
                status_code=400,
                detail="الكمية المطلوبة أكبر من الكمية المتوفرة"
            )

        existing = db.query(ShipmentModel).filter(
            ShipmentModel.tracking_number ==
            shipment_data.tracking_number
        ).first()

        if existing:
            raise HTTPException(
                status_code=400,
                detail="رقم تتبع الشحنة مستخدم مسبقًا"
            )

        shipment = ShipmentModel(
            tracking_number=shipment_data.tracking_number,
            product_id=shipment_data.product_id,
            quantity=shipment_data.quantity,
            origin=shipment_data.origin,
            destination=shipment_data.destination
        )

        product.quantity -= shipment_data.quantity

        db.add(shipment)
        db.commit()
        db.refresh(shipment)

        return shipment

    @staticmethod
    def track_shipment(db: Session, tracking_number: str):

        shipment = db.query(ShipmentModel).filter(
            ShipmentModel.tracking_number == tracking_number
        ).first()

        if not shipment:
            raise HTTPException(
                status_code=404,
                detail="الشحنة غير موجودة"
            )

        return {
            "tracking_number": shipment.tracking_number,
            "status": shipment.status,
            "origin": shipment.origin,
            "destination": shipment.destination
        }

    @staticmethod
    def update_shipment_status(
        db: Session,
        tracking_number: str,
        new_status: str
    ):

        shipment = db.query(ShipmentModel).filter(
            ShipmentModel.tracking_number == tracking_number
        ).first()

        if not shipment:
            raise HTTPException(
                status_code=404,
                detail="الشحنة غير موجودة"
            )

        shipment.status = new_status

        db.commit()
        db.refresh(shipment)

        return shipment