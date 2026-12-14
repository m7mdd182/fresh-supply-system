import pytest
import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi import HTTPException

from core.database import Base
from models.product import ProductModel
from schemas.product_schema import ProductCreate
from services.inventory_service import InventoryService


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

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)


def sample_product():
    return ProductCreate(
        sku="TEST001",
        name="تفاح",
        category="فواكه",
        quantity=20,
        max_temperature=5.0,
        expiry_date=datetime.datetime(2030, 1, 1)
    )


def test_register_product(db):
    product = InventoryService.register_product(
        db, sample_product()
    )
    assert product.name == "تفاح"


def test_duplicate_product(db):
    InventoryService.register_product(db, sample_product())

    with pytest.raises(HTTPException) as error:
        InventoryService.register_product(db, sample_product())

    assert error.value.status_code == 400


def test_normal_storage_temperature(db):
    product = InventoryService.register_product(
        db, sample_product()
    )

    result = InventoryService.audit_storage_conditions(
        db, product.id, 3.0
    )

    assert result["status"] == "NORMAL"


def test_high_storage_temperature(db):
    product = InventoryService.register_product(
        db, sample_product()
    )

    result = InventoryService.audit_storage_conditions(
        db, product.id, 8.0
    )

    assert result["status"] == "ALERT"


def test_missing_product(db):
    with pytest.raises(HTTPException) as error:
        InventoryService.audit_storage_conditions(
            db, 999, 3.0
        )

    assert error.value.status_code == 404