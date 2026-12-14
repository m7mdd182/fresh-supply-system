import hashlib
import secrets

from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.user import UserModel
from schemas.user_schema import UserCreate, UserLogin


class AuthService:

    @staticmethod
    def hash_password(password: str):
        salt = secrets.token_hex(16)
        hashed = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()
        return f"{salt}${hashed}"

    @staticmethod
    def verify_password(password: str, stored_password: str):
        salt, hashed = stored_password.split("$")
        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            100000
        ).hex()
        return secrets.compare_digest(new_hash, hashed)

    @staticmethod
    def register_user(db: Session, user_data: UserCreate):
        existing = db.query(UserModel).filter(
            UserModel.username == user_data.username
        ).first()

        if existing:
            raise HTTPException(
                status_code=400,
                detail="اسم المستخدم مسجل مسبقًا"
            )

        user = UserModel(
            username=user_data.username,
            email=user_data.email,
            hashed_password=AuthService.hash_password(
                user_data.password
            ),
            role=user_data.role
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login_user(db: Session, login_data: UserLogin):
        user = db.query(UserModel).filter(
            UserModel.username == login_data.username
        ).first()

        if not user or not AuthService.verify_password(
            login_data.password,
            user.hashed_password
        ):
            raise HTTPException(
                status_code=401,
                detail="اسم المستخدم أو كلمة المرور غير صحيحة"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="الحساب غير نشط"
            )

        return user

    @staticmethod
    def check_role(user: UserModel, allowed_roles: list):
        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="ليس لديك صلاحية لتنفيذ هذه العملية"
            )

        return True