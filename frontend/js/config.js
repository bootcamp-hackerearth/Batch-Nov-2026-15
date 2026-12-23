/* MFG-CP-03: Shared API base URL and fetch() helper */

const API_BASE_URL = "http://127.0.0.1:5000/api/v1";

/**
 * Sends a request to the MFG-CP-03 Flask API and returns a predictable shape.
 *
 * Example:
 *   const res = await apiRequest("/lots");
 *   if (res.ok) console.log(res.data.lots);
 */
async function apiRequest(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;
  const headers = {
    ...(options.body ? { "Content-Type": "application/json" } : {}),
    ...(options.headers || {}),
  };

  try {
    const response = await fetch(url, {
      ...options,
      headers,
    });

    const rawText = await response.text();
    let data = null;

    if (rawText) {
      try {
        data = JSON.parse(rawText);
      } catch {
        data = { message: rawText };
      }
    }

    return {
      ok: response.ok,
      status: response.status,
      data,
      networkError: false,
    };
  } catch (err) {
    return {
      ok: false,
      status: 0,
      data: {
        error:
          "Cannot reach the Flask API at " +
          API_BASE_URL +
          ". Make sure Flask is running on port 5000 and CORS is enabled.",
      },
      networkError: true,
    };
  }
}
