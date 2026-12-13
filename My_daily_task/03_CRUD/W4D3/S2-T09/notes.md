# Shipment and Shipment Line – SQLAlchemy Models

- Created the `Shipment` model to store shipment details, including shipment ID, customer ID, and shipment date.
- Created the `ShipmentLine` model to store shipped item details, including serial number, lot ID, and quantity.
- Added primary keys, foreign key relationships, nullable fields, and check constraints to maintain data integrity.
- Updated `app.py` to import the new models and register them with Flask-SQLAlchemy.
- Used `db.create_all()` to create missing database tables.

![alt text](image.png)