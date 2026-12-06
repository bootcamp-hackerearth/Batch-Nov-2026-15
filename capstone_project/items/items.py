from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Item(Base):
    __tablename__ = "item"

    item_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True
    )

    item_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        String(300),
        nullable=True
    )