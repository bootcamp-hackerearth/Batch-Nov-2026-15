// W8D4 Guided Lab (S3-T41): Promise chaining, async/await try/catch, and fetch() error display.
const API_BASE = "http://127.0.0.1:5000/api/v1";

const delay = (ms, label) =>
  new Promise((resolve) => setTimeout(() => resolve(`Resolved '${label}' after ${ms} ms`), ms));

// 1. Promise chain demo
document.getElementById("runChainBtn").addEventListener("click", () => {
  const out = document.getElementById("chainOutput");
  out.textContent = "Step 1 pending...";
  delay(400, "Step 1 (fetch metadata)")
    .then((msg1) => {
      out.textContent = `${msg1}\nStep 2 pending...`;
      return delay(400, "Step 2 (parse JSON)");
    })
    .then((msg2) => {
      out.textContent += `\n${msg2}\nChain complete.`;
    })
    .catch((err) => {
      out.textContent = `Chain error: ${err.message}`;
    });
});

// 2. async/await + try/catch demo
document.getElementById("runAsyncBtn").addEventListener("click", async () => {
  const out = document.getElementById("chainOutput");
  out.textContent = "Running async/await...";
  try {
    const a = await delay(300, "Check auth");
    const b = await delay(300, "Load lots");
    out.textContent = `${a}\n${b}\nDone with async/await!`;
  } catch (err) {
    out.textContent = `Caught error: ${err.message}`;
  }
});

// 3. Live fetch() GET against Flask API
const alertEl = document.getElementById("apiAlert");
const apiOut = document.getElementById("apiOutput");

const showBanner = (msg, ok) => {
  alertEl.className = `alert ${ok ? "ok" : "err"}`;
  alertEl.textContent = msg;
};

document.getElementById("fetchLotsBtn").addEventListener("click", async () => {
  apiOut.textContent = "Fetching GET /api/v1/lots ...";
  try {
    const res = await fetch(`${API_BASE}/lots`);
    const data = await res.json();
    if (!res.ok) {
      showBanner(`HTTP ${res.status}: ${data.message || data.error || "API error"}`, false);
      apiOut.textContent = JSON.stringify(data, null, 2);
      return;
    }
    showBanner(`Loaded ${data.count ?? 0} lot(s) from Flask API.`, true);
    apiOut.textContent = JSON.stringify((data.lots || []).slice(0, 3), null, 2);
  } catch (err) {
    showBanner(`Network error: ${err.message} (is Flask running on :5000?)`, false);
    apiOut.textContent = "";
  }
});

// 4. Trigger intentional 404 to prove !res.ok handling
document.getElementById("fetch404Btn").addEventListener("click", async () => {
  apiOut.textContent = "Fetching missing lot to test 404 handling...";
  try {
    const res = await fetch(`${API_BASE}/lots/__nonexistent_demo__`);
    const data = await res.json();
    if (!res.ok) {
      showBanner(`Handled HTTP ${res.status} cleanly: ${data.message || data.error}`, false);
      apiOut.textContent = JSON.stringify(data, null, 2);
    }
  } catch (err) {
    showBanner(`Network error: ${err.message}`, false);
  }
});