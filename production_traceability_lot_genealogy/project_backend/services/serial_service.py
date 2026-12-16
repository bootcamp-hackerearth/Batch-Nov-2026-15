
from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError

from extensions import db
from models.serial import Serial
from models.production_order import ProductionOrder
from models.genealogy_link import GenealogyLink


def calculate_check_digit(value):
    digit_sum = sum(
        int(char) for char in value if char.isdigit()
    )
    return str(digit_sum % 10)


def validate_serial(serial_no):
    if not isinstance(serial_no, str):
        raise ValueError("Serial number must be text")

    parts = serial_no.strip().upper().split("-")

    if len(parts) != 4:
        raise ValueError("Invalid serial number format")

    product_code, date_part, sequence, check_digit = parts

    if len(product_code) != 4 or not product_code.isalnum():
        raise ValueError("Product code must contain 4 characters")

    if len(date_part) != 8 or not date_part.isdigit():
        raise ValueError("Date must use YYYYMMDD format")

    try:
        datetime.strptime(date_part, "%Y%m%d")
    except ValueError:
        raise ValueError("Invalid serial date")

    if len(sequence) != 6 or not sequence.isdigit():
        raise ValueError("Sequence must contain 6 digits")

    if len(check_digit) != 1 or not check_digit.isdigit():
        raise ValueError("Invalid check digit")

    expected = calculate_check_digit(
        product_code + date_part + sequence
    )

    if check_digit != expected:
        raise ValueError("Invalid serial check digit")

    return True


def create_serials(po_id, product_code, production_date, quantity):
    order = ProductionOrder.query.filter_by(
        po_id=po_id
    ).first()

    if not order:
        raise ValueError("Production order not found")

    if not isinstance(product_code, str):
        raise ValueError("Product code must be text")

    product_code = product_code.strip().upper()

    if len(product_code) != 4 or not product_code.isalnum():
        raise ValueError("Product code must contain 4 characters")

    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise ValueError("Quantity must be a whole number")

    if quantity <= 0:
        raise ValueError("Quantity must be greater than zero")

    if quantity > 999999:
        raise ValueError("Maximum serial sequence is 999999")

    try:
        if isinstance(production_date, str):
            production_date = datetime.strptime(
                production_date, "%Y%m%d"
            )
        elif not isinstance(production_date, datetime):
            raise ValueError("Date must use YYYYMMDD format")
    except ValueError:
        raise ValueError("Date must use YYYYMMDD format")

    date_part = production_date.strftime("%Y%m%d")
    prefix = "{}-{}-".format(product_code, date_part)

    existing = Serial.query.filter(
        Serial.serial_no.like(prefix + "%")
    ).all()

    used_sequences = []

    for serial in existing:
        parts = serial.serial_no.split("-")
        if len(parts) == 4 and parts[2].isdigit():
            used_sequences.append(int(parts[2]))

    next_sequence = max(used_sequences, default=0) + 1

    if next_sequence + quantity - 1 > 999999:
        raise ValueError("Not enough serial sequence numbers available")

    created_serials = []

    try:
        for sequence_number in range(
            next_sequence, next_sequence + quantity
        ):
            sequence = "{:06d}".format(sequence_number)

            base = product_code + date_part + sequence
            check_digit = calculate_check_digit(base)

            serial_no = "{}-{}-{}-{}".format(
                product_code,
                date_part,
                sequence,
                check_digit
            )

            serial = Serial(
            serial_no=serial_no,
    item_id=order.item_id,
    po_id=order.po_id,
    produced_at=datetime.now(timezone.utc).replace(tzinfo=None),
    status="produced",
    shipped=False
        )

            db.session.add(serial)
            db.session.flush()

            genealogy = GenealogyLink(
                link_type="pack",
                po_id=order.po_id,
                serial_no=serial_no,
                qty=1
            )

            db.session.add(genealogy)
            created_serials.append(serial)

        db.session.commit()
        return created_serials

    except IntegrityError:
        db.session.rollback()
        raise ValueError("Serial number already exists")

    except Exception:
        db.session.rollback()
        raise


def register_serial(serial_no, po_id):
    serial_no = serial_no.strip().upper() if isinstance(
        serial_no, str
    ) else serial_no

    validate_serial(serial_no)

    order = ProductionOrder.query.filter_by(
        po_id=po_id
    ).first()

    if not order:
        raise ValueError("Production order not found")

    serial = Serial(
        serial_no=serial_no,
    item_id=order.item_id,
    po_id=order.po_id,
    produced_at=datetime.now(timezone.utc).replace(tzinfo=None),
    status="produced",
    shipped=False
    )

    try:
        db.session.add(serial)
        db.session.flush()

        genealogy = GenealogyLink(
            link_type="pack",
            po_id=order.po_id,
            serial_no=serial_no,
            qty=1
        )

        db.session.add(genealogy)
        db.session.commit()

        return serial

    except IntegrityError:
        db.session.rollback()
        raise ValueError("Serial number already registered")

    except Exception:
        db.session.rollback()
        raise


def get_all_serials():
    return Serial.query.order_by(
        Serial.produced_at.desc()
    ).all()


def get_serial_by_number(serial_no):
    serial = Serial.query.filter_by(
        serial_no=serial_no.strip().upper()
    ).first()

    if not serial:
        raise ValueError("Serial not found")

    return serial


def search_serials(search_term):
    if not search_term or not search_term.strip():
        raise ValueError("Search term is required")

    search_term = search_term.strip()

    return Serial.query.filter(
        db.or_(
            Serial.serial_no.ilike(
                "%{}%".format(search_term)
            ),
            Serial.po_id.ilike(
                "%{}%".format(search_term)
            ),
            Serial.item_id.ilike(
                "%{}%".format(search_term)
            )
        )
    ).all()
