
const lotForm = document.getElementById("lotForm");

if (lotForm) {
    lotForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("lotMessage");

        const lotData = {
            item_id: document.getElementById("item_id").value.trim(),
            lot_number: document.getElementById("lot_number").value.trim(),
            quantity: document.getElementById("quantity").value,
            unit: document.getElementById("unit").value.trim(),
            supplier_id: document.getElementById("supplier_id").value.trim() || null,
            supplier_lot_no: document.getElementById("supplier_lot_no").value.trim() || null
        };

        message.textContent = "Creating lot...";
        message.className = "mt-4 text-info";

        try {
            const response = await fetch("/api/v1/lots", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(lotData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Unable to create lot.");
            }

            message.textContent = `Lot created successfully! Lot ID: ${result.lot_id}`;
            message.className = "mt-4 text-success";

            lotForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-4 text-danger";
        }
    });
}

// Add child lot quantity fields dynamically
const addChildLotButton = document.getElementById("addChildLot");
const childLotsContainer = document.getElementById("childLots");

if (addChildLotButton && childLotsContainer) {
    addChildLotButton.addEventListener("click", function () {
        const childCount = childLotsContainer.querySelectorAll(".child-lot-row").length + 1;

        const row = document.createElement("div");
        row.className = "row g-2 mb-2 child-lot-row";

        row.innerHTML = `
            <div class="col">
                <input
                    type="number"
                    class="form-control child-quantity"
                    min="0.001"
                    step="0.001"
                    required
                    placeholder="Child ${childCount} quantity"
                >
            </div>
            <div class="col-auto">
                <button
                    type="button"
                    class="btn btn-outline-danger remove-child"
                    aria-label="Remove child lot ${childCount}"
                >
                    Remove
                </button>
            </div>
        `;

        childLotsContainer.appendChild(row);
    });

    childLotsContainer.addEventListener("click", function (event) {
        if (event.target.classList.contains("remove-child")) {
            const rows = childLotsContainer.querySelectorAll(".child-lot-row");

            if (rows.length > 2) {
                event.target.closest(".child-lot-row").remove();
            }
        }
    });
}


// Submit split lot request
const splitLotForm = document.getElementById("splitLotForm");

if (splitLotForm) {
    splitLotForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("splitLotMessage");

        const lotId = document.getElementById("parent_lot_id").value.trim();

        const quantities = Array.from(
            document.querySelectorAll(".child-quantity")
        ).map(input => Number(input.value));

        const parts = quantities.map(quantity => ({
            quantity: quantity
        }));

        message.textContent = "Splitting lot...";
        message.className = "mt-4 text-info";

        try {
            const response = await fetch(
                `/api/v1/lots/${encodeURIComponent(lotId)}/split`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ parts })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Unable to split lot.");
            }

            message.innerHTML = `
                <strong>Lot split successfully!</strong>
                <p>Created child lot IDs:</p>
                <ul>
                    ${result.child_lot_ids.map(id => `<li>${id}</li>`).join("")}
                </ul>
            `;

            message.className = "mt-4 text-success";

            splitLotForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-4 text-danger";
        }
    });
}
// Place Lot on Hold
const holdLotForm = document.getElementById("holdLotForm");

if (holdLotForm) {
    holdLotForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const lotId = document.getElementById("hold_lot_id").value.trim();
        const reason = document.getElementById("hold_reason").value.trim();
        const message = document.getElementById("holdLotMessage");

        try {
            const response = await fetch(
                `/api/v1/lots/${encodeURIComponent(lotId)}/hold`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ reason })
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Unable to place lot on hold");
            }

            message.textContent = "Success! Lot has been placed on hold.";
            message.className = "mt-3 text-success";

            holdLotForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-3 text-danger";
        }
    });
}

// Create Production Order
const productionOrderForm = document.getElementById("productionOrderForm");

if (productionOrderForm) {
    productionOrderForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("productionOrderMessage");

        const productionOrderData = {
    po_id: document.getElementById("po_id").value.trim(),
    item_id: document.getElementById("item_id").value.trim(),
    lot_id: document.getElementById("lot_id").value.trim(),
    qty_planned: Number(document.getElementById("qty_planned").value)
    };
        message.textContent = "Creating production order...";
        message.className = "mt-3 text-info";

        try {
            const response = await fetch("/api/v1/production-orders", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(productionOrderData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to create production order."
                );
            }

            message.textContent =
                `Production Order created successfully! ID: ${result.po_id}`;

            message.className = "mt-3 text-success";

            productionOrderForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-3 text-danger";
        }
    });
}
// Consume Material Lot
const consumeLotForm = document.getElementById("consumeLotForm");

if (consumeLotForm) {
    consumeLotForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("consumeLotMessage");

        const poId = document.getElementById("consume_po_id").value.trim();
        const lotId = document.getElementById("consume_lot_id").value.trim();

        const consumptionData = {
            lot_id: lotId,
            operation_seq: Number(
                document.getElementById("operation_seq").value
            ),
            qty: Number(
                document.getElementById("consume_qty").value
            )
        };

        message.textContent = "Processing material consumption...";
        message.className = "mt-3 text-info";

        try {
            const response = await fetch(
                `/api/v1/production-orders/${encodeURIComponent(poId)}/consume`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(consumptionData)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to consume material."
                );
            }

            message.textContent =
    `Material successfully consumed! Genealogy Link ID: ${result.link_id}`;

            message.className = "mt-3 text-success";

            consumeLotForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-3 text-danger";
        }
    });
}

// Create Serial Number
const serialForm = document.getElementById("serialForm");

if (serialForm) {
    serialForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("serialMessage");

        const serialData = {
            serial_no: document.getElementById("serial_no").value.trim(),
            item_id: document.getElementById("serial_item_id").value.trim(),
            po_id: document.getElementById("serial_po_id").value.trim()
        };

        message.textContent = "Generating serial number...";
        message.className = "mt-3 text-info";

        try {
            const response = await fetch("/api/v1/serials", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(serialData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to generate serial number."
                );
            }

            message.textContent =
                `Serial generated successfully! Serial Number: ${result.serial_no}`;

            message.className = "mt-3 text-success";

            serialForm.reset();

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-3 text-danger";
        }
    });
}


// Switch between Serial and Lot shipment fields
const shipmentType = document.getElementById("shipment_type");
const serialShipmentField = document.getElementById("serialShipmentField");
const lotShipmentField = document.getElementById("lotShipmentField");
const shipmentSerialInput = document.getElementById("shipment_serial_no");
const shipmentLotInput = document.getElementById("shipment_lot_id");

if (shipmentType) {
    shipmentType.addEventListener("change", function () {
        const isSerial = shipmentType.value === "serial";

        serialShipmentField.hidden = !isSerial;
        lotShipmentField.hidden = isSerial;

        shipmentSerialInput.disabled = !isSerial;
        shipmentSerialInput.required = isSerial;

        shipmentLotInput.disabled = isSerial;
        shipmentLotInput.required = !isSerial;
    });
}

// Create Shipment
const shipmentForm = document.getElementById("shipmentForm");

if (shipmentForm) {
    shipmentForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const message = document.getElementById("shipmentMessage");
        const type = shipmentType.value;

        const line = {
            qty: Number(document.getElementById("shipment_qty").value)
        };

        if (type === "serial") {
            line.serial_no = shipmentSerialInput.value.trim();
        } else {
            line.lot_id = shipmentLotInput.value.trim();
        }

        const shipmentData = {
            ship_id: document.getElementById("ship_id").value.trim(),
            customer_id: document.getElementById("customer_id").value.trim(),
            lines: [line]
        };

        message.textContent = "Creating shipment...";
        message.className = "mt-3 text-info";

        try {
            const response = await fetch("/api/v1/shipments", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(shipmentData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.error || "Unable to create shipment."
                );
            }

            message.textContent =
                `Shipment created successfully! Shipment ID: ${result.ship_id}`;

            message.className = "mt-3 text-success";

            shipmentForm.reset();

            shipmentType.dispatchEvent(new Event("change"));

        } catch (error) {
            message.textContent = error.message;
            message.className = "mt-3 text-danger";
        }
    });
}
