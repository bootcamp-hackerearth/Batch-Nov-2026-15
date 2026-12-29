<!DOCTYPE html>
<html lang="en" data-bs-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>W7D4 · Bootstrap 5 Utilities Lab (S3-T26)</title>
  <link
    href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
    rel="stylesheet"
  >
  <style>
    :root { --accent-amber: #f59e0b; }
    .lab-bar { border-bottom: 3px solid var(--accent-amber); }
    .grid-demo-box {
      border: 1px dashed var(--bs-border-color);
      border-top: 3px solid var(--accent-amber);
      border-radius: 0.4rem;
    }
  </style>
</head>
<body class="bg-body-tertiary d-flex flex-column min-vh-100">
  <header class="bg-dark text-white lab-bar">
    <nav class="navbar navbar-expand-lg navbar-dark container py-2" aria-label="Bootstrap lab nav">
      <a class="navbar-brand fw-bold d-flex align-items-center gap-2" href="#">
        <span class="badge text-bg-warning font-monospace">W7D4</span>
        <span>Bootstrap 5.3 Lab · MFG-CP-03</span>
      </a>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#labNav" aria-label="Toggle nav">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="labNav">
        <ul class="navbar-nav ms-auto me-lg-3 gap-1">
          <li class="nav-item"><a class="nav-link" href="../../frontend/trace.html">Trace UI (S3-T27)</a></li>
          <li class="nav-item"><a class="nav-link" href="../../frontend/lots.html">Lots</a></li>
          <li class="nav-item"><a class="nav-link" href="../../frontend/shipments.html">Shipments</a></li>
        </ul>
        <button type="button" id="bsThemeBtn" class="btn btn-outline-light btn-sm fw-semibold">Light Mode</button>
      </div>
    </nav>
  </header>

  <main class="container py-4 flex-grow-1">
    <!-- Alerts & Flex utilities -->
    <div class="alert alert-warning d-flex flex-wrap justify-content-between align-items-center gap-2" role="alert">
      <span><strong>S3-T26:</strong> Bootstrap 12-column grid, spacing/flex utilities, tabs, accordion, and modal demo.</span>
      <span class="badge text-bg-dark font-monospace">data-bs-theme</span>
    </div>

    <!-- 12-column Responsive Grid -->
    <section class="card shadow-sm mb-4">
      <div class="card-header d-flex justify-content-between align-items-center">
        <h1 class="h6 fw-bold mb-0">12-Column Responsive Grid (g-3)</h1>
        <span class="small font-monospace text-body-secondary">col-6 col-md-4 col-xl-3</span>
      </div>
      <div class="card-body">
        <div class="row g-3">
          <div class="col-6 col-md-4 col-xl-3">
            <div class="p-3 bg-body grid-demo-box h-100">
              <div class="small text-body-secondary text-uppercase font-monospace">Root Lots</div>
              <div class="fs-3 fw-bold font-monospace">2</div>
            </div>
          </div>
          <div class="col-6 col-md-4 col-xl-3">
            <div class="p-3 bg-body grid-demo-box h-100">
              <div class="small text-body-secondary text-uppercase font-monospace">Upstream</div>
              <div class="fs-3 fw-bold font-monospace">4</div>
            </div>
          </div>
          <div class="col-6 col-md-4 col-xl-3">
            <div class="p-3 bg-body grid-demo-box h-100">
              <div class="small text-body-secondary text-uppercase font-monospace">Orders</div>
              <div class="fs-3 fw-bold font-monospace">1</div>
            </div>
          </div>
          <div class="col-6 col-md-12 col-xl-3">
            <div class="p-3 bg-body grid-demo-box h-100">
              <div class="small text-body-secondary text-uppercase font-monospace">Links</div>
              <div class="fs-3 fw-bold font-monospace">5</div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Nav Tabs + Modal + Accordion -->
    <div class="row g-4 mb-4">
      <div class="col-12 col-lg-7">
        <section class="card shadow-sm h-100">
          <div class="card-header">
            <ul class="nav nav-tabs card-header-tabs" role="tablist">
              <li class="nav-item" role="presentation">
                <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#tabPreview" type="button" role="tab">Table Preview</button>
              </li>
              <li class="nav-item" role="presentation">
                <button class="nav-link" data-bs-toggle="tab" data-bs-target="#tabUtilities" type="button" role="tab">Utility Classes</button>
              </li>
            </ul>
          </div>
          <div class="card-body tab-content">
            <div class="tab-pane fade show active" id="tabPreview" role="tabpanel">
              <div class="table-responsive">
                <table class="table table-striped table-hover align-middle mb-0">
                  <thead>
                    <tr><th>Type</th><th>Parent Lot</th><th>Target</th><th class="text-end">Qty</th></tr>
                  </thead>
                  <tbody class="font-monospace small">
                    <tr><td><span class="badge text-bg-info">split</span></td><td>gold-1</td><td>gold-1-a</td><td class="text-end">100</td></tr>
                    <tr><td><span class="badge text-bg-warning">consume</span></td><td>copper-1</td><td>po-02</td><td class="text-end">9</td></tr>
                    <tr><td><span class="badge text-bg-success">pack</span></td><td>copper-1</td><td>ENGINE-...</td><td class="text-end">1</td></tr>
                  </tbody>
                </table>
              </div>
            </div>
            <div class="tab-pane fade" id="tabUtilities" role="tabpanel">
              <div class="d-flex flex-wrap gap-2">
                <span class="badge text-bg-primary p-2">d-flex</span>
                <span class="badge text-bg-secondary p-2">justify-content-between</span>
                <span class="badge text-bg-success p-2">gap-2</span>
                <span class="badge text-bg-danger p-2">table-responsive</span>
                <span class="badge text-bg-warning p-2">p-3 mb-4</span>
                <span class="badge text-bg-info p-2">data-bs-theme</span>
              </div>
            </div>
          </div>
        </section>
      </div>

      <div class="col-12 col-lg-5">
        <section class="card shadow-sm h-100">
          <div class="card-header d-flex justify-content-between align-items-center">
            <h2 class="h6 fw-bold mb-0">Accordion &amp; Modal</h2>
            <button type="button" class="btn btn-warning btn-sm fw-bold" data-bs-toggle="modal" data-bs-target="#infoModal">
              Open Modal
            </button>
          </div>
          <div class="card-body">
            <div class="accordion" id="traceFaq">
              <div class="accordion-item">
                <h3 class="accordion-header">
                  <button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#q1">
                    Why wrap tables in .table-responsive?
                  </button>
                </h3>
                <div id="q1" class="accordion-collapse collapse show" data-bs-parent="#traceFaq">
                  <div class="accordion-body small">
                    Prevents wide genealogy columns from forcing horizontal overflow across the whole page on phones.
                  </div>
                </div>
              </div>
              <div class="accordion-item">
                <h3 class="accordion-header">
                  <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#q2">
                    How does data-bs-theme work?
                  </button>
                </h3>
                <div id="q2" class="accordion-collapse collapse" data-bs-parent="#traceFaq">
                  <div class="accordion-body small">
                    Flipping <code>data-bs-theme</code> on <code>&lt;html&gt;</code> switches cards, alerts, tables, inputs, and modals together.
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>
  </main>

  <div class="modal fade" id="infoModal" tabindex="-1" aria-labelledby="infoModalLabel" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h2 class="modal-title h6 fw-bold" id="infoModalLabel">Bootstrap 5 Modal Demo</h2>
          <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body small">
          This dialog uses zero custom JavaScript — handled directly by <code>bootstrap.bundle.min.js</code>.
        </div>
        <div class="modal-footer">
          <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Close</button>
          <a href="../../frontend/trace.html" class="btn btn-warning btn-sm fw-bold">Open Trace UI</a>
        </div>
      </div>
    </div>
  </div>

  <footer class="bg-body border-top text-center py-3 small font-monospace text-body-secondary">
    W7D4 Bootstrap 5 Lab (S3-T26) · Rajnish Kumar · Pod 15
  </footer>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
  <script>
    const html = document.documentElement;
    const btn = document.getElementById("bsThemeBtn");
    btn.addEventListener("click", () => {
      const next = html.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-bs-theme", next);
      btn.textContent = next === "dark" ? "Light Mode" : "Dark Mode";
    });
  </script>
</body>
</html>