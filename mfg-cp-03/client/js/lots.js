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
                "Lot registered successfully! Lot ID:" ;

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