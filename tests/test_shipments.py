import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi import HTTPException

from core.database import Base
from models.product import ProductModel
from services.logistic_service import LogisticService
from schemas.shipment_schema import ShipmentCreate


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    product = ProductModel(
        sku="TEST001",
        name="تفاح",
        category="فواكه",
        quantity=20,
        max_temperature=5.0,
        expiry_date=__import__("datetime").datetime(2030, 1, 1)
    )

    session.add(product)
    session.commit()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


def sample_shipment():
    return ShipmentCreate(
        tracking_number="SHIP001",
        product_id=1,
        quantity=5,
        origin="الأحساء",
        destination="الرياض"
    )


def test_create_shipment(db):
    shipment = LogisticService.create_shipment(
        db, sample_shipment()
    )

    assert shipment.tracking_number == "SHIP001"


def test_track_shipment(db):
    LogisticService.create_shipment(db, sample_shipment())

    result = LogisticService.track_shipment(
        db, "SHIP001"
    )

    assert result["status"] == "PENDING"


def test_missing_shipment(db):
    with pytest.raises(HTTPException) as error:
        LogisticService.track_shipment(db, "UNKNOWN")

    assert error.value.status_code == 404


def test_quantity_exceeds_stock(db):
    shipment = sample_shipment()
    shipment.quantity = 50

    with pytest.raises(HTTPException) as error:
        LogisticService.create_shipment(db, shipment)

    assert error.value.status_code == 400


def test_duplicate_tracking_number(db):
    LogisticService.create_shipment(db, sample_shipment())

    with pytest.raises(HTTPException) as error:
        LogisticService.create_shipment(db, sample_shipment())

    assert error.value.status_code == 400