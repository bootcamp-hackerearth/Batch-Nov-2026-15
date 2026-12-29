# TraceFlow – Serial Tracking Module

The module provides functionality to generate, register, search, retrieve, and manage product serial numbers through Flask REST APIs.

### UI Components Implemented

![alt text](screenshots/image.png)

- Sidebar navigation with active Serial Tracking menu.
- Top navigation bar with workspace information.
- Manufacturing Operations page heading.
- Serial management overview banner.
- Summary cards displaying serial record count and API connection status.
- Serial generation form.
- Manual serial registration form.
- Serial records table.
- Search and refresh controls.
- Individual serial details section.
- Responsive layout for desktop, tablet, and mobile screens.

## Serial Generation Form

![alt text](screenshots/image-1.png)

Created a form with the following fields:

| Field | Description |
|---|---|
| Production Order ID | Identifies the production order |
| Product Code | Accepts exactly four alphanumeric characters |
| Production Date | Selects the production date |
| Quantity | Specifies the number of serials to generate |

### Validations
- All fields are required.
- Product code must contain exactly four alphanumeric characters.
- Quantity must be between 1 and 999999.
- HTML5 form validation is enabled.
- Production date is converted from `YYYY-MM-DD` to `YYYYMMDD` before sending it to Flask.
- Submit button displays a loading state during generation.

## Flask API Integration

![alt text](screenshots/image-2.png)

Integrated all five existing serial-related backend endpoints.

| Method | Endpoint | Functionality |
|---|---|---|
| POST | `/api/serials/generate` | Generate multiple serial numbers |
| POST | `/api/serials/register` | Manually register a serial |
| GET | `/api/serials` | Retrieve all serial records |
| GET | `/api/serials/search?q=...` | Search serial records |
| GET | `/api/serials/<serial_no>` | Retrieve individual serial details |

## JavaScript Functionality

Implemented the following frontend functions in `js/serials.js`:

| Function | Purpose |
|---|---|
| `apiRequest()` | Handles API requests and responses |
| `showMessage()` | Displays success and error messages |
| `updateApiStatus()` | Updates API connection status |
| `clearSerialTable()` | Clears the serial records table |
| `updateSerialCount()` | Updates serial record counts |
| `displaySerials()` | Displays serial records dynamically |
| `getAllSerials()` | Retrieves all serial records |
| `searchSerials()` | Searches serial numbers |
| `getSerialByNumber()` | Retrieves individual serial details |

