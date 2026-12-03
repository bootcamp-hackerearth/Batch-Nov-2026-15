import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

from traceability.database import Base


class Serial(Base):

    __tablename__ = "serial"

    serial_no = Column(String, primary_key=True)
    item_id = Column(String, nullable=False)

    po_id = Column(
        UUID(as_uuid=True),
        ForeignKey("production_order.po_id"),
        nullable=False
    )

    produced_at = Column(DateTime(timezone=True), nullable=False)

    status = Column(String, nullable=False, default="produced")
    
def generate_serial(product_part, date_part, sequence):

    if not all(part.isdigit() for part in
               [product_part, date_part, sequence]):
        raise ValueError("All parts must contain digits only")

    first_part = product_part + date_part + sequence

    check = sum(int(digit) for digit in first_part) % 10

    return first_part + str(check)


def validate_serial(serial_no):

    if not serial_no.isdigit() or len(serial_no) < 2:
        return False

    first_part = serial_no[:-1]

    check = sum(int(digit) for digit in first_part) % 10

    return serial_no[-1] == str(check)