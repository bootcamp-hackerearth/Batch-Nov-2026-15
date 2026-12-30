/* MFG-CP-03: Forward Trace Tab Logic (W7D5 · S3-T30)
   Connects to:
     GET /api/v1/trace/forward/{lot_id}
     GET /api/v1/lots (quick lot picker + unit lookup)
   Wrapped in an IIFE so declarations stay isolated from trace.js. */
(function () {
  let fwdLotsCache = [];
  let fwdPayload = null;

  function unitForFwdLot(lotId) {
    if (!lotId) return "";
    const fromCache = fwdLotsCache.find((l) => l.lot_id === lotId);
    if (fromCache && fromCache.unit) return fromCache.unit;
    if (fwdPayload?.source_lot?.lot_id === lotId && fwdPayload.source_lot.unit) {
      return fwdPayload.source_lot.unit;
    }
    const down = (fwdPayload?.downstream_lots || []).find((l) => l.lot_id === lotId);
    return down?.unit || "";
  }

  async function loadForwardLotPicker() {
    const res = await apiRequest("/lots");
    if (!res.ok) return;
    fwdLotsCache = Array.isArray(res.data?.lots) ? res.data.lots : [];

    const sel = document.getElementById("fwdLotSelect");
    const dl = document.getElementById("fwdLotSuggestions");
    if (!sel || !dl) return;

    sel.innerHTML = '<option value="">— Lots —</option>';
    dl.innerHTML = "";

    for (const lot of fwdLotsCache) {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = `${lot.lot_id} (${formatQtyWithUnit(lot.quantity, lot.unit)})`;
      sel.appendChild(opt);

      const dOpt = document.createElement("option");
      dOpt.value = lot.lot_id;
      dOpt.label = `Lot · ${lot.item_id} [${lot.status}]`;
      dl.appendChild(dOpt);
    }
  }

  function renderFwdSourceCard(data) {
    const card = document.getElementById("fwdSourceCard");
    card.innerHTML = "";
    const src = data.source_lot || {};

    const top = document.createElement("div");
    top.className = "d-flex flex-column flex-lg-row justify-content-between align-items-lg-center gap-3";

    const left = document.createElement("div");
    const ey = document.createElement("div");
    ey.className = "d-flex flex-wrap align-items-center gap-2 mb-2";
    const typePill = document.createElement("span");
    typePill.className = "link-pill link-split";
    typePill.textContent = "Source Lot";
    const ruleLabel = document.createElement("span");
    ruleLabel.className = "page-title-eyebrow";
    ruleLabel.textContent = "Unpruned Forward Trace (R-05)";
    ey.append(typePill, ruleLabel);

    const h2 = document.createElement("h2");
    h2.className = "h3 fw-bold mono mb-1 text-break";
    h2.textContent = src.lot_id || "-";

    const meta = document.createElement("div");
    meta.className = "text-secondary-custom small";
    meta.textContent =
      `Item: ${src.item_id || "-"} · Lot No: ${src.lot_number || "-"} · ` +
      `Supplier: ${src.supplier_id || "-"} · Qty: ${formatQtyWithUnit(src.quantity, src.unit)} · ` +
      `Received: ${formatDateTimeIST(src.received_at)}`;

    left.append(ey, h2, meta);

    const right = document.createElement("div");
    right.className = "d-flex flex-wrap align-items-center gap-2 flex-shrink-0";
    right.appendChild(makeStatusBadgeElement(src.status, true));

    if (src.lot_id) {
      const recallLink = document.createElement("a");
      recallLink.className = "btn btn-mes-ghost btn-sm";
      recallLink.href = `recall.html?lot=${encodeURIComponent(src.lot_id)}`;
      recallLink.textContent = "Open Recall Scope →";
      right.appendChild(recallLink);
    }

    top.append(left, right);
    card.appendChild(top);
  }

  function renderFwdFlowStrip(data) {
    const strip = document.getElementById("fwdFlowStrip");
    strip.innerHTML = "";

    const src = data.source_lot || {};
    const downLots = Array.isArray(data.downstream_lots) ? data.downstream_lots : [];
    const pos = Array.isArray(data.production_orders) ? data.production_orders : [];
    const serials = Array.isArray(data.serials) ? data.serials : [];
    const ships = Array.isArray(data.shipments) ? data.shipments : [];

    const makeNode = (title, items, cls = "") => {
      const node = document.createElement("div");
      node.className = `chain-node ${cls}`;
      const hdr = document.createElement("div");
      hdr.className = "page-title-eyebrow mb-2";
      hdr.textContent = title;
      node.appendChild(hdr);

      if (items.length === 0) {
        const empty = document.createElement("div");
        empty.className = "small text-muted-custom";
        empty.textContent = "None reached";
        node.appendChild(empty);
      } else {
        const wrap = document.createElement("div");
        wrap.className = "d-flex flex-wrap gap-1";
        items.slice(0, 8).forEach((txt) => {
          const chip = document.createElement("span");
          chip.className = "module-state-plan";
          chip.style.textTransform = "none";
          chip.textContent = txt;
          wrap.appendChild(chip);
        });
        if (items.length > 8) {
          const more = document.createElement("span");
          more.className = "small text-muted-custom align-self-center ms-1";
          more.textContent = `+${items.length - 8} more`;
          wrap.appendChild(more);
        }
        node.appendChild(wrap);
      }
      return node;
    };

    const arrow = () => {
      const el = document.createElement("div");
      el.className = "chain-arrow";
      el.setAttribute("aria-hidden", "true");
      el.textContent = "→";
      return el;
    };

    strip.appendChild(makeNode("Source Lot", [src.lot_id || "-"], "is-root"));
    strip.appendChild(arrow());
    strip.appendChild(makeNode("Downstream Lots", downLots.map((l) => l.lot_id)));
    strip.appendChild(arrow());
    strip.appendChild(makeNode("Production Orders", pos.map((p) => `${p.po_id} (${p.item_id})`)));
    strip.appendChild(arrow());
    strip.appendChild(makeNode("Finished Serials", serials.map((s) => s.serial_no)));
    strip.appendChild(arrow());
    strip.appendChild(makeNode("Shipments", ships.map((sh) => `${sh.ship_id} (${sh.customer_id})`), "is-target"));
  }

  function renderFwdEntities(data) {
    const downLots = Array.isArray(data.downstream_lots) ? data.downstream_lots : [];
    const pos = Array.isArray(data.production_orders) ? data.production_orders : [];
    const serials = Array.isArray(data.serials) ? data.serials : [];
    const ships = Array.isArray(data.shipments) ? data.shipments : [];

    // 1. Downstream lots
    document.getElementById("fwdLotsCount").textContent = String(downLots.length);
    const lotsBody = document.getElementById("fwdLotsBody");
    lotsBody.innerHTML = "";
    if (downLots.length === 0) {
      lotsBody.appendChild(emptyRow(5, "No downstream split or merged child lots."));
    } else {
      for (const lot of downLots) {
        const tr = document.createElement("tr");
        const tdId = document.createElement("td");
        tdId.className = "lot-id-cell";
        tdId.textContent = lot.lot_id || "-";

        const tdItem = document.createElement("td");
        tdItem.textContent = lot.item_id || "-";

        const tdNo = document.createElement("td");
        tdNo.className = "mono";
        tdNo.textContent = lot.lot_number || "-";

        const tdQty = document.createElement("td");
        tdQty.className = "text-end mono fw-bold";
        tdQty.textContent = formatQtyWithUnit(lot.quantity, lot.unit);

        const tdSt = document.createElement("td");
        tdSt.appendChild(makeStatusBadgeElement(lot.status, true));

        tr.append(tdId, tdItem, tdNo, tdQty, tdSt);
        lotsBody.appendChild(tr);
      }
    }

    // 2. Production orders
    document.getElementById("fwdPosCount").textContent = String(pos.length);
    const posBody = document.getElementById("fwdPosBody");
    posBody.innerHTML = "";
    if (pos.length === 0) {
      posBody.appendChild(emptyRow(5, "No production orders consumed from this lot branch."));
    } else {
      for (const po of pos) {
        const tr = document.createElement("tr");
        const tdId = document.createElement("td");
        tdId.className = "lot-id-cell";
        tdId.textContent = po.po_id || "-";

        const tdItem = document.createElement("td");
        tdItem.textContent = po.item_id || "-";

        const tdPlan = document.createElement("td");
        tdPlan.className = "text-end mono fw-bold";
        tdPlan.textContent = formatNum(po.qty_planned);

        const tdStart = document.createElement("td");
        tdStart.className = "mono small text-muted-custom";
        tdStart.textContent = formatDateTimeIST(po.started_at);

        const tdSt = document.createElement("td");
        tdSt.appendChild(makeStatusBadgeElement(po.status, false));

        tr.append(tdId, tdItem, tdPlan, tdStart, tdSt);
        posBody.appendChild(tr);
      }
    }

    // 3. Serials
    document.getElementById("fwdSerialsCount").textContent = String(serials.length);
    const serBody = document.getElementById("fwdSerialsBody");
    serBody.innerHTML = "";
    if (serials.length === 0) {
      serBody.appendChild(emptyRow(5, "No finished serials linked downstream of this lot."));
    } else {
      for (const s of serials) {
        const tr = document.createElement("tr");
        const tdSer = document.createElement("td");
        tdSer.className = "lot-id-cell text-break";
        tdSer.textContent = s.serial_no || "-";

        const tdItem = document.createElement("td");
        tdItem.textContent = s.item_id || "-";

        const tdPo = document.createElement("td");
        tdPo.className = "mono";
        tdPo.textContent = s.po_id || "—";

        const tdLot = document.createElement("td");
        tdLot.className = s.lot_id ? "mono" : "small text-muted-custom";
        tdLot.textContent = s.lot_id || "—";

        const tdSt = document.createElement("td");
        tdSt.appendChild(makeStatusBadgeElement(s.status, false));

        tr.append(tdSer, tdItem, tdPo, tdLot, tdSt);
        serBody.appendChild(tr);
      }
    }

    // 4. Shipments (with lines from trace.py)
    document.getElementById("fwdShipmentsCount").textContent = String(ships.length);
    const shipBody = document.getElementById("fwdShipmentsBody");
    shipBody.innerHTML = "";
    if (ships.length === 0) {
      shipBody.appendChild(emptyRow(4, "No customer shipments linked downstream of this lot."));
    } else {
      for (const sh of ships) {
        const tr = document.createElement("tr");
        const tdId = document.createElement("td");
        tdId.className = "lot-id-cell";
        tdId.textContent = sh.ship_id || "-";

        const tdCust = document.createElement("td");
        tdCust.textContent = sh.customer_id || "-";

        const tdDate = document.createElement("td");
        tdDate.className = "mono small text-muted-custom";
        tdDate.textContent = formatDateTimeIST(sh.ship_date);

        const tdLines = document.createElement("td");
        const lines = Array.isArray(sh.lines) ? sh.lines : [];
        if (lines.length === 0) {
          const none = document.createElement("span");
          none.className = "small text-muted-custom";
          none.textContent = "—";
          tdLines.appendChild(none);
        } else {
          const wrap = document.createElement("div");
          wrap.className = "d-flex flex-wrap gap-1";
          for (const ln of lines) {
            const chip = document.createElement("span");
            chip.className = "module-state-plan";
            chip.style.textTransform = "none";
            if (ln.serial_no) {
              chip.textContent = `${ln.serial_no} (1 unit)`;
            } else {
              const u = unitForFwdLot(ln.lot_id);
              chip.textContent = `${ln.lot_id || "?"} (${formatQtyWithUnit(ln.qty, u)})`;
            }
            wrap.appendChild(chip);
          }
          tdLines.appendChild(wrap);
        }

        tr.append(tdId, tdCust, tdDate, tdLines);
        shipBody.appendChild(tr);
      }
    }
  }

  function renderFwdLinksTable() {
    const allLinks = Array.isArray(fwdPayload?.genealogy_links) ? fwdPayload.genealogy_links : [];
    const query = (document.getElementById("fwdLinksFilterInput").value || "").trim().toLowerCase();
    const typeFilter = document.getElementById("fwdLinksTypeFilter").value;

    const shown = allLinks.filter((lk) => {
      const lt = String(lk.link_type || "").toLowerCase();
      if (typeFilter !== "all" && lt !== typeFilter) return false;
      if (!query) return true;
      return [lk.parent_lot_id, lk.child_lot_id, lk.po_id, lk.serial_no, lk.reason, lt]
        .filter(Boolean)
        .join(" ")
        .toLowerCase()
        .includes(query);
    });

    document.getElementById("fwdLinksCount").textContent =
      shown.length === allLinks.length ? String(allLinks.length) : `${shown.length} / ${allLinks.length}`;

    const tbody = document.getElementById("fwdLinksBody");
    tbody.innerHTML = "";
    if (allLinks.length === 0) {
      tbody.appendChild(emptyRow(9, "No outgoing genealogy links found for this lot."));
      return;
    }
    if (shown.length === 0) {
      tbody.appendChild(emptyRow(9, "No links match the current filter."));
      return;
    }

    const allowed = new Set(["consume", "split", "merge", "pack", "ship", "correction"]);
    for (const lk of shown) {
      const tr = document.createElement("tr");

      const tdType = document.createElement("td");
      const lt = String(lk.link_type || "").toLowerCase();
      const pill = document.createElement("span");
      pill.className = `link-pill ${allowed.has(lt) ? `link-${lt}` : "text-bg-secondary"}`;
      pill.textContent = lt || "-";
      tdType.appendChild(pill);

      const tdPar = document.createElement("td");
      tdPar.className = lk.parent_lot_id ? "mono fw-bold" : "small text-muted-custom";
      tdPar.textContent = lk.parent_lot_id || "—";

      const tdChild = document.createElement("td");
      tdChild.className = lk.child_lot_id ? "mono" : "small text-muted-custom";
      tdChild.textContent = lk.child_lot_id || "—";

      const tdPo = document.createElement("td");
      tdPo.className = lk.po_id ? "mono" : "small text-muted-custom";
      tdPo.textContent = lk.po_id || "—";

      const tdOp = document.createElement("td");
      tdOp.className = "text-center mono";
      tdOp.textContent = lk.operation_seq != null ? String(lk.operation_seq) : "—";

      const tdSer = document.createElement("td");
      tdSer.className = lk.serial_no ? "mono" : "small text-muted-custom";
      tdSer.textContent = lk.serial_no || "—";

      const tdQty = document.createElement("td");
      tdQty.className = "text-end mono fw-bold";
      tdQty.textContent = formatQtyWithUnit(lk.qty, unitForFwdLot(lk.parent_lot_id));

      const tdReason = document.createElement("td");
      tdReason.className = "small";
      tdReason.textContent = lk.reason || "—";

      const tdTime = document.createElement("td");
      tdTime.className = "mono small text-muted-custom";
      tdTime.textContent = formatDateTimeIST(lk.created_at);

      tr.append(tdType, tdPar, tdChild, tdPo, tdOp, tdSer, tdQty, tdReason, tdTime);
      tbody.appendChild(tr);
    }
  }

  async function runForwardTrace(rawLotId) {
    clearStatus();
    const lotId = String(rawLotId || "").trim();
    const resultsEl = document.getElementById("fwdResultsSection");
    if (!lotId) {
      showStatus("Enter or pick a source Lot ID to run Forward Trace.", "danger");
      document.getElementById("fwdLotIdInput").focus();
      return;
    }

    const btn = document.getElementById("runForwardBtn");
    btn.disabled = true;

    try {
      const res = await apiRequest(`/trace/forward/${encodeURIComponent(lotId)}`);
      if (!res.ok) {
        resultsEl.classList.add("d-none");
        fwdPayload = null;
        showStatus(`${res.status ? `Error (${res.status}): ` : ""}${extractApiError(res.data, res.status)}`, "danger");
        return;
      }

      fwdPayload = res.data;
      const downCount = (res.data.downstream_lots || []).length;
      const poCount = (res.data.production_orders || []).length;
      const serCount = (res.data.serials || []).length;
      const ships = res.data.shipments || [];
      const custCount = new Set(ships.map((s) => s.customer_id).filter(Boolean)).size;
      const linkCount = (res.data.genealogy_links || []).length;

      document.getElementById("fwdStatLots").textContent = String(downCount);
      document.getElementById("fwdStatPos").textContent = String(poCount);
      document.getElementById("fwdStatSerials").textContent = String(serCount);
      document.getElementById("fwdStatShips").textContent = String(ships.length);
      document.getElementById("fwdStatCustomersSub").textContent = `${custCount} customer${custCount === 1 ? "" : "s"} reached`;

      document.getElementById("fwdLinksFilterInput").value = "";
      document.getElementById("fwdLinksTypeFilter").value = "all";

      renderFwdSourceCard(res.data);
      renderFwdFlowStrip(res.data);
      renderFwdEntities(res.data);
      renderFwdLinksTable();
      document.getElementById("fwdRawJsonPre").textContent = JSON.stringify(res.data, null, 2);

      resultsEl.classList.remove("d-none");
      showStatus(
        `Forward trace complete for ${lotId}: ${downCount} downstream lot(s), ${poCount} PO(s), ` +
        `${serCount} serial(s), ${ships.length} shipment(s), ${linkCount} link(s).`,
        "success"
      );
      showSuccessToast("Forward Trace Complete", `${lotId} · ${ships.length} shipment(s)`);
    } finally {
      btn.disabled = false;
    }
  }

  document.addEventListener("DOMContentLoaded", async () => {
    const fwdForm = document.getElementById("forwardForm");
    if (!fwdForm) return;

    document.getElementById("fwdLotSelect").addEventListener("change", (ev) => {
      if (ev.target.value) document.getElementById("fwdLotIdInput").value = ev.target.value;
    });

    fwdForm.addEventListener("submit", (ev) => {
      ev.preventDefault();
      runForwardTrace(document.getElementById("fwdLotIdInput").value);
    });

    document.getElementById("clearForwardBtn").addEventListener("click", () => {
      clearStatus();
      document.getElementById("fwdLotIdInput").value = "";
      document.getElementById("fwdLotSelect").value = "";
      document.getElementById("fwdResultsSection").classList.add("d-none");
      fwdPayload = null;
    });

    document.getElementById("fwdLinksFilterInput").addEventListener("input", debounce(renderFwdLinksTable, 300));
    document.getElementById("fwdLinksTypeFilter").addEventListener("change", renderFwdLinksTable);

    document.getElementById("fwdCopyJsonBtn").addEventListener("click", async () => {
      if (!fwdPayload) return;
      try {
        await navigator.clipboard.writeText(JSON.stringify(fwdPayload, null, 2));
        showSuccessToast("Copied JSON", fwdPayload.source_lot?.lot_id || "");
      } catch {
        showStatus("Could not access clipboard — expand JSON and copy manually.", "warning");
      }
    });

    // Clear banner when toggling between Backward and Forward tabs
    document.querySelectorAll('#traceModeTabs button[data-bs-toggle="tab"]').forEach((tabBtn) => {
      tabBtn.addEventListener("shown.bs.tab", clearStatus);
    });

    await loadForwardLotPicker();

    // Support deep-link: trace.html?mode=forward&lot=<id>
    const params = new URLSearchParams(window.location.search);
    const fwdLot = params.get("lot") || params.get("forward");
    if (params.get("mode") === "forward" || fwdLot) {
      bootstrap.Tab.getOrCreateInstance(document.getElementById("forward-tab")).show();
      if (fwdLot) {
        document.getElementById("fwdLotIdInput").value = fwdLot;
        runForwardTrace(fwdLot);
      }
    }
  });
})();