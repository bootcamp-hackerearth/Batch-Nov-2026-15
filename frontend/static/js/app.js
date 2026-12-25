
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
