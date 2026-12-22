# Production Traceability & Lot Genealogy API

## 1. Project Overview

The **Production Traceability & Lot Genealogy** API supports
manufacturing traceability across lots, production orders, serial
numbers, shipments, and genealogy relationships.

The API is organized into these modules:

-   **Lot Management** -- create, retrieve, search, split, and merge
    lots.
-   **Production Management** -- create production orders and record or
    view material consumption.
-   **Serial Management** -- generate, register, search, and retrieve
    serial numbers.
-   **Shipment Management** -- create serial-based or bulk-lot shipments
    and retrieve shipment records.
-   **Traceability** -- perform backward trace, forward trace, and
    recall-scope queries.

The endpoint list and example payloads below follow the supplied Postman
collection.

## 2. Base URL

``` text
http://127.0.0.1:5000
```

The Postman collection uses `base_url` as a variable. Change it if the
Flask API is running on a different host or port.

## 3. General Request Format

-   Send JSON request bodies with `Content-Type: application/json`.
-   Replace Postman placeholders such as `{{lot_id}}`, `{{po_id}}`,
    `{{serial_no}}`, and `{{ship_id}}` with valid values.
-   Successful create operations documented in the collection return
    **201 Created**.
-   Successful retrieval operations documented in the collection return
    **200 OK**.
-   Invalid input may return **400 Bad Request**.
-   A requested record that does not exist may return **404 Not Found**.

## 4. API Endpoints

### 4.1 Lot Management

  Method   Endpoint                      Description
  -------- ----------------------------- -----------------------------
  POST     `/api/lots`                   Create a lot
  GET      `/api/lots`                   Retrieve all lots
  GET      `/api/lots/{lot_id}`          Retrieve lot details
  GET      `/api/lots?q={search_term}`   Search lots
  POST     `/api/lots/{lot_id}/split`    Split a lot into child lots
  POST     `/api/lots/merge`             Merge compatible lots

#### Create Lot

**Request**

``` http
POST /api/lots
```

``` json
{
  "item_id": "ITEM-001",
  "lot_number": "LOT-2026-001",
  "quantity": 100,
  "unit": "kg",
  "supplier_id": "SUP-001",
  "supplier_lot_no": "SUPLOT-001"
}
```

Required fields: `item_id`, `lot_number`, `quantity`, `unit`, and
`supplier_id`.

Validation: - Quantity must be positive. - Quantity can contain at most
three decimal places.

Expected response: `201 Created`.

#### Search Lots

**Request**

``` http
GET /api/lots?q=LOT-2026
```

The `q` parameter is required. It searches by lot number, item ID, or
supplier ID.

Expected response: `200 OK`. A missing or blank `q` returns
`400 Bad Request`.

#### Split Lot

**Request**

``` http
POST /api/lots/{lot_id}/split
```

``` json
{
  "child_lots": [
    {
      "lot_number": "LOT-2026-001-A",
      "item_id": "ITEM-001",
      "quantity": 40,
      "unit": "kg",
      "supplier_id": "SUP-001",
      "supplier_lot_no": "SUPLOT-001-A"
    },
    {
      "lot_number": "LOT-2026-001-B",
      "item_id": "ITEM-001",
      "quantity": 60,
      "unit": "kg",
      "supplier_id": "SUP-001",
      "supplier_lot_no": "SUPLOT-001-B"
    }
  ],
  "reason": "Production batch split"
}
```

Validation: - At least two child lots are required. - Child quantities
must total the parent lot quantity. - Child item, supplier, and unit
must match the parent. - The parent lot must not be held or consumed.

Expected response: `201 Created`.

#### Merge Lots

**Request**

``` http
POST /api/lots/merge
```

``` json
{
  "lot_ids": [
    "FIRST-LOT-UUID",
    "SECOND-LOT-UUID"
  ],
  "new_lot_number": "LOT-2026-MERGED-001",
  "reason": "Combine compatible supplier lots"
}
```

Use at least two distinct existing lots. All selected lots must have the
same item, supplier, and unit, and must be available or released.

Expected response: `201 Created`.

### 4.2 Production Management

  -----------------------------------------------------------------------------------------------
  Method                  Endpoint                                        Description
  ----------------------- ----------------------------------------------- -----------------------
  POST                    `/api/production/orders`                        Create a production
                                                                          order

  GET                     `/api/production/orders`                        Retrieve all production
                                                                          orders

  GET                     `/api/production/orders/{po_id}`                Retrieve production
                                                                          order details

  GET                     `/api/production/orders/{po_id}/consumptions`   View material
                                                                          consumption history

  POST                    `/api/production/orders/{po_id}/consumptions`   Record material
                                                                          consumption
  -----------------------------------------------------------------------------------------------

#### Create Production Order

**Request**

``` http
POST /api/production/orders
```

``` json
{
  "po_id": "PO-2026-001",
  "item_id": "ITEM-001",
  "qty_planned": 100,
  "qty_good": 0,
  "started_at": "2026-12-21T09:00:00",
  "finished_at": null
}
```

Required fields: `po_id`, `item_id`, and `qty_planned`.

Validation: - `qty_good` defaults to `0`. - Planned quantity must be
positive. - Good quantity must be between zero and planned quantity. -
Supplied dates must be ISO datetime strings.

Expected response: `201 Created`.

#### Record Material Consumption

**Request**

``` http
POST /api/production/orders/{po_id}/consumptions
```

``` json
{
  "lot_id": "LOT-UUID",
  "quantity": 10,
  "operation_seq": 1
}
```

Validation: - The lot must be available or released. - Held or consumed
lots cannot be consumed. - Consumption quantity cannot exceed the
available lot quantity. - `operation_seq` is optional; when supplied, it
must be a positive integer.

Expected response: `201 Created`.

The consumption history endpoint returns the material consumption
genealogy links for the specified production order.

### 4.3 Serial Management

  Method   Endpoint                                Description
  -------- --------------------------------------- -----------------------------------
  POST     `/api/serials/generate`                 Generate serial numbers
  POST     `/api/serials/register`                 Register a serial number manually
  GET      `/api/serials`                          Retrieve all serial numbers
  GET      `/api/serials/search?q={search_term}`   Search serial numbers
  GET      `/api/serials/{serial_no}`              Retrieve serial details

#### Generate Serials

**Request**

``` http
POST /api/serials/generate
```

``` json
{
  "po_id": "PO-2026-001",
  "product_code": "TEST",
  "production_date": "20261221",
  "quantity": 3
}
```

Validation: - The production order must exist. - `product_code` must
contain exactly four alphanumeric characters. - `production_date` must
use `YYYYMMDD`. - Quantity must be a positive whole number, up to
999999.

Generated serials are linked to the production order.

Expected response: `201 Created`.

#### Register Serial Manually

**Request**

``` http
POST /api/serials/register
```

``` json
{
  "serial_no": "TEST-20261221-000001-7",
  "po_id": "PO-2026-001"
}
```

The serial number must follow this format:

``` text
PRODUCT-YYYYMMDD-NNNNNN-C
```

The check digit must be valid, and the production order must exist.

Expected response: `201 Created`.

#### Search Serials

**Request**

``` http
GET /api/serials/search?q=TEST
```

The `q` parameter is required. It searches by serial number, production
order ID, or item ID.

Expected response: `200 OK`. A missing or blank `q` returns
`400 Bad Request`.

### 4.4 Shipment Management

  Method   Endpoint                     Description
  -------- ---------------------------- --------------------------------
  POST     `/api/shipments/serial`      Create a serial-based shipment
  POST     `/api/shipments/bulk-lot`    Create a bulk-lot shipment
  GET      `/api/shipments`             Retrieve all shipments
  GET      `/api/shipments/{ship_id}`   Retrieve shipment details

#### Create Serial Shipment

**Request**

``` http
POST /api/shipments/serial
```

``` json
{
  "customer_id": "CUST-001",
  "serial_numbers": [
    "TEST-20261221-000001-7"
  ],
  "ship_date": "2026-12-21"
}
```

Validation: - `customer_id` is required. - `serial_numbers` must be a
non-empty array of unique existing serial numbers. - Serials must be in
produced and not-yet-shipped state. - `ship_date` must use `YYYY-MM-DD`.

The serial status becomes `shipped` after successful shipment creation.

Expected response: `201 Created`.

#### Create Bulk Lot Shipment

**Request**

``` http
POST /api/shipments/bulk-lot
```

``` json
{
  "customer_id": "CUST-001",
  "lot_id": "LOT-UUID",
  "quantity": 5,
  "ship_date": "2026-12-21"
}
```

Validation: - The lot must exist. - Held or consumed lots cannot be
shipped. - Shipment quantity cannot exceed the available lot quantity.

Expected response: `201 Created`.

### 4.5 Traceability

  Method   Endpoint                         Description
  -------- -------------------------------- ------------------------------
  GET      `/api/trace/backward/{lot_id}`   Trace upstream parent lots
  GET      `/api/trace/forward/{lot_id}`    Trace downstream child lots
  GET      `/api/trace/recall/{lot_id}`     Retrieve recall impact scope

#### Backward Trace

``` http
GET /api/trace/backward/{lot_id}
```

Returns the target lot, upstream parent lots, and related genealogy
links.

#### Forward Trace

``` http
GET /api/trace/forward/{lot_id}
```

Returns the target lot, downstream child lots, and related genealogy
links.

#### Recall Scope

``` http
GET /api/trace/recall/{lot_id}
```

Returns downstream affected lots, `affected_lot_count`, genealogy links,
and related serial numbers.

All three traceability endpoints are documented to return `200 OK` for
an existing lot and `404 Not Found` for an unknown lot.

## 5. HTTP Status Codes

  Status code   Meaning
  ------------- ----------------------------------
  200           Request completed successfully
  201           Resource created successfully
  400           Invalid or missing request input
  404           Requested resource not found

These are the status codes documented by the supplied Postman
collection. Refer to the actual API response for endpoint-specific error
details.

## 6. Postman Testing

A Postman collection is provided:

`production_traceability_postman_collection.json`

To test the API:

1.  Start the Flask application and ensure the configured database is
    available.
2.  Open Postman.
3.  Import the collection JSON file.
4.  Set `base_url` to the running API address (default:
    `http://127.0.0.1:5000`).
5.  Create the required records before testing dependent endpoints.
6.  Replace placeholder variables with IDs and serial numbers returned
    by successful requests.
7.  Send requests and verify the HTTP status and response body.

The collection defines these variables:

  Variable      Purpose
  ------------- ---------------------------
  `base_url`    API base address
  `lot_id`      Existing lot UUID
  `lot_id_1`    First lot UUID for merge
  `lot_id_2`    Second lot UUID for merge
  `po_id`       Production order ID
  `serial_no`   Existing serial number
  `ship_id`     Existing shipment ID

## 7. Important Notes and Scope

-   Create the production order before generating or manually
    registering serials against it.
-   Create lots before recording material consumption or creating
    bulk-lot shipments.
-   Use existing lot IDs and serial numbers for detail, traceability,
    and shipment requests.
-   Split and merge operations require lots that satisfy the validation
    rules described above.
-   The supplied Postman collection covers Lot, Production, Serial,
    Shipment, and Traceability modules.
-   **Hold Management is not documented in this collection** because its
    route and service implementation were not included in the collection
    source. Keep the existing Hold Management Postman folder and
    document its endpoints separately against the implemented routes.

## 8. API Collection Format

The supplied Postman collection uses **Postman Collection v2.1.0**
format.
