# Production Traceability API

- Implemented Flask REST API endpoints for production traceability.
- Worked on backward trace using serial number and lot ID.
- Worked on forward trace using lot ID.
- Retrieved related lots and production orders through genealogy links.
- Retrieved serial and shipment information for forward trace.

## API Endpoints Tested

### 1. Backward Trace – Serial

![alt text](screenshots/image.png)

- Endpoint: `GET /api/v1/trace/backward?serial=<serial_number>`
- Tested backward trace using a serial number.
- Verified the related lot and production order details.

### 2. Backward Trace – Lot

![alt text](screenshots/image-1.png)

- Endpoint: `GET /api/v1/trace/backward?lot=<lot_id>`
- Tested backward trace using a lot ID.
- Verified the related genealogy information.

### 3. Forward Trace – Lot

![alt text](screenshots/image-2.png)

- Endpoint: `GET /api/v1/trace/forward?lot=<lot_id>`
- Tested forward trace using a lot ID.
- Retrieved related production orders, serials, shipments, and customer IDs.
