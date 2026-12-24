const lotForm = document.getElementById("lotForm");
const responseMessage = document.getElementById("responseMessage");

lotForm.addEventListener("submit", async function (event) {

    // Prevent the page from refreshing.
    event.preventDefault();

    // Collect form values.
    const lotData = {
        item_id: document.getElementById("item_id").value.trim(),
        lot_number: document.getElementById("lot_number").value.trim(),
        quantity: document.getElementById("quantity").value,
        unit: document.getElementById("unit").value,
        supplier_id: document.getElementById("supplier_id").value.trim() || null,
        supplier_lot_no: document.getElementById("supplier_lot_no").value.trim() || null
    };

    try {

        // Send data to the Flask API.
        const response = await fetch("http://127.0.0.1:5000/api/v1/lots", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(lotData)
        });

        const result = await response.json();

        if (response.ok) {
            responseMessage.textContent =
                "Lot registered successfully!" ;

            responseMessage.style.color = "green";
            lotForm.reset();
            console.log("Lot registered successfully:", result);
        } else {
            responseMessage.textContent =
                result.message || "Failed to register lot.";

            responseMessage.style.color = "red";
        }

    } catch (error) {

        responseMessage.textContent =
            "Unable to connect to the server. Please check whether Flask is running.";

        responseMessage.style.color = "red";

        console.error("Error:", error);
    }

});

// Split an existing lot
const splitLotButton = document.getElementById("splitLotButton");
const splitResponseMessage = document.getElementById("splitResponseMessage");

splitLotButton.addEventListener("click", async function () {

    const lotId = document.getElementById("splitLotId").value.trim();

    const quantity1 = Number(
        document.getElementById("childQuantity1").value
    );

    const quantity2 = Number(
        document.getElementById("childQuantity2").value
    );

    // Validate the input values.
    if (!lotId || quantity1 <= 0 || quantity2 <= 0 ||
        !Number.isFinite(quantity1) || !Number.isFinite(quantity2)) {

        splitResponseMessage.textContent =
            "Please enter a valid Lot ID and both child quantities.";

        splitResponseMessage.style.color = "red";
        return;
    }

    // Ask for confirmation before splitting.
    const confirmed = confirm(
        `Are you sure you want to split this lot into ${quantity1} and ${quantity2}?`
    );

    if (!confirmed) {
        splitResponseMessage.textContent = "Lot split cancelled.";
        splitResponseMessage.style.color = "black";
        return;
    }

    try {

        const response = await fetch(
            `http://127.0.0.1:5000/api/v1/lots/${encodeURIComponent(lotId)}/split`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    parts: [
                        { quantity: quantity1 },
                        { quantity: quantity2 }
                    ]
                })
            }
        );

        const result = await response.json();

        if (response.ok) {

            splitResponseMessage.textContent =
                `Lot split successfully! Child Lots`;

            splitResponseMessage.style.color = "green";

            console.log("Lot split successfully:", result);

        } else {

            splitResponseMessage.textContent =
                result.message || "Failed to split lot.";

            splitResponseMessage.style.color = "red";
        }

    } catch (error) {

        splitResponseMessage.textContent =
            "Unable to connect to the server. Please check whether Flask is running.";

        splitResponseMessage.style.color = "red";

        console.error("Split error:", error);
    }

});