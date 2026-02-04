"""
App Models Config
"""

from sqlalchemy import Column, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from sqlalchemy.dialects.postgresql import UUID

import uuid


class User(Base):
    __tablename__ = "users" # Used for creating the tables name

    id: Mapped[uuid.UUID] =  mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[String] = mapped_column(String(30))
    email: Mapped[String] = mapped_column(String(), unique=True)
    _password_hash: Mapped[String] = mapped_column(String())

