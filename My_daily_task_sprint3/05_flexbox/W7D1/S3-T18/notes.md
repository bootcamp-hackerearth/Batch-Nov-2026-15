# Production Management 

Implemented the Production Management module in TraceFlow to manage production orders, record raw material consumption, and view consumption history.

![alt text](screenshots/image.png)

### Backend Integration
- Connected the frontend with Flask production APIs.
- Integrated the following endpoints:
  - `GET /api/production/orders`
  - `POST /api/production/orders`
  - `GET /api/production/orders/<po_id>`
  - `GET /api/production/orders/<po_id>/consumptions`
  - `POST /api/production/orders/<po_id>/consumptions`

### JavaScript Functionality

![alt text](screenshots/image-1.png)

- Fetch and display production orders.
- Calculate total production orders and quantities.
- Populate the production order dropdown.
- Record material consumption.
- Display consumption history.
- Added success and error notifications.
- Added refresh functionality and form validation.
- Improved material lot selection for easier user interaction.

### Testing
- Verified production orders are loaded from the Flask backend.

![alt text](screenshots/image-3.png)

- Tested material consumption submission.
- Verified successful consumption notification.

![alt text](screenshots/image-2.png)

- Checked material consumption history.
- Confirmed frontend and backend API communication.

