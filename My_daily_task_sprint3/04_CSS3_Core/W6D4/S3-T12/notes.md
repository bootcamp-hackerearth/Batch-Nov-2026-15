# Hold Lot Functionality

- Added a Hold button in the View Lots page for each available lot.
- Designed a custom popup using HTML and CSS instead of browser alert and prompt dialogs.
- Added fields for Hold Reason and Inspection Reference.
- Integrated the frontend with the Flask API using `POST /api/holds/lots/{lot_id}`.
- Added form validation and success/error status messages.
- Refreshed the lot list after successfully placing a lot on hold.
- Disabled the Hold button for lots that are already on hold.

### 1. Hold Lot Popup
![Hold Lot Popup](screenshots/image.png.png)

### 3. Flask API Response
![Flask API Response](screenshots/image-1.png)

Successfully implemented and tested the Hold Lot functionality with a custom popup and Flask backend integration. The lot status is updated to `hold` after a successful request.