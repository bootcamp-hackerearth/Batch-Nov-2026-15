"""OPTIONAL / REMOVABLE DEV PLUGIN: Delete Lot & Genealogy Branch (Backend + Frontend).

Remove THIS SINGLE FILE and restart Flask to disable both:
  1. DELETE /api/v1/lots/<lot_id>?cascade=true  (backend route)
  2. Delete button, confirmation modal, and tree-branch vanish animation (UI)

NOTE (R-04): Production traceability genealogy is normally append-only.
Keep this file only for development / invalid test-lot cleanup.
"""

from __future__ import annotations

from collections import deque
from typing import Any

from flask import Blueprint, Response, jsonify, request
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from traceability.api.blueprints.lots import GenealogyLink, Lot, SessionLocal

dev_delete_bp = Blueprint("dev_lot_delete", __name__, url_prefix="/api/v1")


def _collect_branch_lot_ids(session: Any, root_lot_id: str) -> list[str]:
    """Collect root_lot_id and downstream child lots linked via GenealogyLink."""
    visited: list[str] = []
    seen: set[str] = set()
    queue: deque[str] = deque([root_lot_id])

    while queue:
        current = queue.popleft()
        if current in seen:
            continue
        seen.add(current)
        visited.append(current)

        child_rows = (
            session.query(GenealogyLink.child_lot_id)
            .filter(
                GenealogyLink.parent_lot_id == current,
                GenealogyLink.child_lot_id.isnot(None),
            )
            .all()
        )
        for (child_id,) in child_rows:
            if child_id and child_id not in seen:
                queue.append(child_id)

    return visited


def _collect_referencing_fks(engine: Any) -> dict[str, list[tuple[str, str, str]]]:
    """Map referenced_table -> [(child_table, child_col, ref_col), ...] via SQLAlchemy inspect."""
    insp = inspect(engine)
    fk_map: dict[str, list[tuple[str, str, str]]] = {}
    for table_name in insp.get_table_names():
        for fk in insp.get_foreign_keys(table_name):
            ref_table = fk.get("referred_table")
            constrained = fk.get("constrained_columns") or []
            referred = fk.get("referred_columns") or []
            if not ref_table or len(constrained) != 1 or len(referred) != 1:
                continue
            fk_map.setdefault(ref_table, []).append(
                (table_name, constrained[0], referred[0])
            )
    return fk_map


def _quote_ident(name: str, dialect_name: str) -> str:
    if dialect_name == "mysql":
        return f"`{name.replace('`', '``')}`"
    return f'"{name.replace(chr(34), chr(34) * 2)}"'


def _delete_referencing_rows(
    session: Any,
    fk_map: dict[str, list[tuple[str, str, str]]],
    target_table: str,
    target_values: list[str],
    skip_tables: set[str],
    deleted_counts: dict[str, int],
    dialect_name: str,
    insp: Any,
    depth: int = 0,
) -> None:
    """Recursively delete rows referencing target_table.col IN target_values."""
    if not target_values or depth > 6:
        return

    for child_table, child_col, _ref_col in fk_map.get(target_table, []):
        if child_table in skip_tables:
            continue

        q_table = _quote_ident(child_table, dialect_name)
        q_col = _quote_ident(child_col, dialect_name)
        placeholders = ", ".join(f":p{i}" for i in range(len(target_values)))
        params = {f"p{i}": v for i, v in enumerate(target_values)}

        pk_cols = insp.get_pk_constraint(child_table).get("constrained_columns") or []
        if len(pk_cols) == 1 and child_table in fk_map:
            q_pk = _quote_ident(pk_cols[0], dialect_name)
            sel_sql = text(
                f"SELECT {q_pk} FROM {q_table} WHERE {q_col} IN ({placeholders})"
            )
            child_ids = [
                str(r[0])
                for r in session.execute(sel_sql, params).fetchall()
                if r[0] is not None
            ]
            if child_ids:
                _delete_referencing_rows(
                    session,
                    fk_map,
                    child_table,
                    child_ids,
                    skip_tables | {child_table},
                    deleted_counts,
                    dialect_name,
                    insp,
                    depth + 1,
                )

        del_sql = text(f"DELETE FROM {q_table} WHERE {q_col} IN ({placeholders})")
        res = session.execute(del_sql, params)
        if res.rowcount and res.rowcount > 0:
            deleted_counts[child_table] = deleted_counts.get(child_table, 0) + int(res.rowcount)


@dev_delete_bp.delete("/lots/<string:lot_id>")
def delete_lot_and_branch(lot_id: str):
    """Delete a lot and (when cascade=true) its downstream genealogy branch."""
    cascade = request.args.get("cascade", "false").lower() in ("1", "true", "yes")

    with SessionLocal() as session:
        root_lot = session.get(Lot, lot_id)
        if not root_lot:
            return jsonify({"error": "Not Found", "message": f"Lot '{lot_id}' not found"}), 404

        branch_lot_ids = _collect_branch_lot_ids(session, lot_id) if cascade else [lot_id]
        lot_table = Lot.__tablename__
        link_table = GenealogyLink.__tablename__

        if not cascade:
            link_count = (
                session.query(GenealogyLink)
                .filter(
                    (GenealogyLink.parent_lot_id == lot_id)
                    | (GenealogyLink.child_lot_id == lot_id)
                )
                .count()
            )
            if link_count > 0:
                return jsonify({
                    "error": "Conflict",
                    "rule": "R-04",
                    "message": (
                        f"Lot '{lot_id}' has {link_count} genealogy link(s). "
                        "Pass ?cascade=true to remove the branch."
                    ),
                }), 409

        deleted_counts: dict[str, int] = {}
        try:
            engine = session.get_bind()
            insp = inspect(engine)
            dialect_name = engine.dialect.name
            fk_map = _collect_referencing_fks(engine)

            # 1. Remove any non-genealogy_link referencing rows (e.g., consumptions, serials, shipments)
            _delete_referencing_rows(
                session,
                fk_map,
                lot_table,
                branch_lot_ids,
                skip_tables={lot_table, link_table},
                deleted_counts=deleted_counts,
                dialect_name=dialect_name,
                insp=insp,
            )

            # 2. Remove genealogy links touching any lot in this branch
            links_deleted = (
                session.query(GenealogyLink)
                .filter(
                    GenealogyLink.parent_lot_id.in_(branch_lot_ids)
                    | GenealogyLink.child_lot_id.in_(branch_lot_ids)
                )
                .delete(synchronize_session=False)
            )
            if links_deleted:
                deleted_counts[link_table] = int(links_deleted)

            # 3. Remove lots in the branch
            lots_deleted = (
                session.query(Lot)
                .filter(Lot.lot_id.in_(branch_lot_ids))
                .delete(synchronize_session=False)
            )
            deleted_counts[lot_table] = int(lots_deleted)

            session.commit()
        except IntegrityError as exc:
            session.rollback()
            return jsonify({
                "error": "Conflict",
                "message": f"Cannot delete lot '{lot_id}' due to a database constraint: {exc.orig}",
            }), 409
        except SQLAlchemyError as exc:
            session.rollback()
            return jsonify({
                "error": "Database Error",
                "message": str(exc),
            }), 500

        return jsonify({
            "deleted_root_lot_id": lot_id,
            "deleted_lot_ids": branch_lot_ids,
            "deleted_counts": deleted_counts,
            "cascade": cascade,
        }), 200


FRONTEND_DELETE_JS = r"""/* MFG-CP-03 Optional Delete Plugin (served from dev_lot_delete.py)
   Deleting dev_lot_delete.py disables BOTH the API route and this UI button/modal. */
(function () {
  if (window.__MFG_DELETE_PLUGIN_LOADED__) return;
  window.__MFG_DELETE_PLUGIN_LOADED__ = true;

  var deleteState = { lotId: "" };

  /* 1. Inject Delete button, modal warning, and tree-branch vanish CSS */
  var style = document.createElement("style");
  style.id = "dev-lot-delete-styles";
  style.textContent = [
    ".btn-act-delete {",
    "  background-color: var(--act-del-bg, #fef2f2);",
    "  color: var(--act-del-fg, #991b1b);",
    "  border-color: var(--act-del-bd, #fca5a5);",
    "  border-bottom-color: var(--act-del-lip, #dc2626);",
    "}",
    ".btn-mes-danger {",
    "  background-color: #b91c1c; color: #ffffff;",
    "  border: 1px solid #7f1d1d; border-bottom: 3px solid #7f1d1d;",
    "  border-radius: 0.4rem; font-weight: 700; font-size: 0.94rem; padding: 0.55rem 1.2rem;",
    "}",
    ".btn-mes-danger:hover { background-color: #991b1b; color: #ffffff; }",
    ".btn-mes-danger:disabled { opacity: 0.5; cursor: not-allowed; }",
    ".delete-warning-box {",
    "  background-color: var(--act-del-bg, #fef2f2); color: var(--act-del-fg, #991b1b);",
    "  border: 1px solid var(--act-del-bd, #fca5a5); border-left: 4px solid #dc2626;",
    "  border-radius: 0.42rem; padding: 0.85rem 1rem; font-size: 0.92rem; line-height: 1.48;",
    "}",
    ".prune-cell {",
    "  padding: 0 !important; border-bottom: 1px solid var(--act-del-bd, #fca5a5) !important;",
    "  background-color: var(--act-del-bg, #fef2f2) !important; overflow: hidden;",
    "}",
    ".prune-stage {",
    "  display: flex; align-items: center; justify-content: space-between; gap: 1.25rem;",
    "  padding: 0 1.25rem; overflow: hidden;",
    "  transition: height 0.28s cubic-bezier(0.4, 0, 0.2, 1), opacity 0.24s ease;",
    "}",
    ".prune-stage.is-collapsing { height: 0 !important; opacity: 0; }",
    ".prune-label {",
    "  font-family: var(--font-mono, monospace); font-size: 0.9rem; font-weight: 700;",
    "  color: var(--act-del-fg, #991b1b); white-space: nowrap;",
    "}",
    ".branch-svg { flex: 1; max-width: 34rem; height: 50px; overflow: visible; }",
    ".branch-trunk { fill: none; stroke: #dc2626; stroke-width: 3; stroke-linecap: round; stroke-dasharray: 100; stroke-dashoffset: 0; animation: branch-retract 0.32s ease-in 0.38s forwards; }",
    ".branch-line { fill: none; stroke: #f97316; stroke-width: 2.3; stroke-linecap: round; }",
    ".branch-line.b1 { stroke-dasharray: 216; stroke-dashoffset: 0; animation: branch-retract 0.38s ease-in 0.08s forwards; }",
    ".branch-line.b2 { stroke-dasharray: 240; stroke-dashoffset: 0; animation: branch-retract 0.36s ease-in 0.14s forwards; }",
    ".branch-line.b3 { stroke-dasharray: 196; stroke-dashoffset: 0; animation: branch-retract 0.38s ease-in 0.1s forwards; }",
    ".branch-node { fill: #ef4444; stroke: #fee2e2; stroke-width: 1.6; transform-box: fill-box; transform-origin: center; }",
    ".branch-node.leaf { animation: node-vanish 0.28s ease-in 0.04s forwards; }",
    ".branch-node.joint { fill: #f59e0b; animation: node-vanish 0.24s ease-in 0.34s forwards; }",
    ".branch-node.root { fill: #dc2626; animation: node-vanish 0.22s ease-in 0.56s forwards; }",
    "@keyframes branch-retract { to { stroke-dashoffset: 240; opacity: 0; } }",
    "@keyframes node-vanish { 0% { transform: scale(1.25); opacity: 1; } 100% { transform: scale(0); opacity: 0; } }",
    "@media (prefers-reduced-motion: reduce) { .branch-trunk, .branch-line, .branch-node { animation: none !important; } }"
  ].join("\n");
  document.head.appendChild(style);

  /* 2. Inject Delete Confirmation Modal */
  var modalWrap = document.createElement("div");
  modalWrap.innerHTML = [
    '<div class="modal fade" id="deleteLotModal" tabindex="-1" aria-labelledby="deleteLotModalLabel" aria-hidden="true">',
    '  <div class="modal-dialog modal-dialog-centered">',
    '    <form id="deleteLotForm" class="modal-content">',
    '      <div class="modal-header modal-header-slate">',
    '        <h2 class="modal-title h5 fw-bold mb-0 text-danger" id="deleteLotModalLabel">Delete Lot &amp; Genealogy Branch</h2>',
    '        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>',
    '      </div>',
    '      <div class="modal-body">',
    '        <p id="deleteLotInfo" class="mono mb-3 fw-bold"></p>',
    '        <div class="delete-warning-box mb-3">',
    '          <strong>Warning — Destructive Action:</strong> Deleting this lot will permanently remove its connected',
    '          <strong>genealogy tree branch</strong> (child lots, parent/child links, and dependent rows).',
    '          <div class="mt-2 small"><strong>R-04 Note:</strong> Production genealogy is normally append-only. Use Delete only for invalid/test lots.</div>',
    '        </div>',
    '        <div id="deleteModalAlert" class="alert alert-danger d-none py-2 small" role="alert"></div>',
    '        <div class="form-check">',
    '          <input class="form-check-input" type="checkbox" id="confirmDeleteCheck">',
    '          <label class="form-check-label" for="confirmDeleteCheck">',
    '            I understand this permanently deletes this lot and its genealogy branch.',
    '          </label>',
    '        </div>',
    '      </div>',
    '      <div class="modal-footer">',
    '        <button type="button" class="btn btn-mes-ghost" data-bs-dismiss="modal">Cancel</button>',
    '        <button type="submit" id="confirmDeleteBtn" class="btn btn-mes-danger" disabled>Confirm Delete &amp; Prune</button>',
    '      </div>',
    '    </form>',
    '  </div>',
    '</div>'
  ].join("\n");
  document.body.appendChild(modalWrap.firstElementChild);

  function showDeleteErr(msg) {
    var el = document.getElementById("deleteModalAlert");
    el.className = "alert alert-danger py-2 small";
    el.textContent = msg;
  }

  function clearDeleteErr() {
    var el = document.getElementById("deleteModalAlert");
    el.className = "alert alert-danger d-none py-2 small";
    el.textContent = "";
  }

  function openDeleteModal(tr) {
    var lotId = tr.dataset.lotId || "";
    if (!lotId) return;
    if (typeof closeReasonPopover === "function") closeReasonPopover();
    if (typeof clearStatus === "function") clearStatus();
    clearDeleteErr();

    var cells = tr.querySelectorAll("td");
    var lotNo = cells[2] ? cells[2].textContent.trim() : lotId;
    var qtyText = cells[3] ? cells[3].textContent.trim() : "";

    deleteState.lotId = lotId;
    document.getElementById("deleteLotInfo").textContent =
      "Target Lot: " + lotId + " (" + lotNo + ") — " + qtyText;
    document.getElementById("confirmDeleteCheck").checked = false;
    document.getElementById("confirmDeleteBtn").disabled = true;

    bootstrap.Modal.getOrCreateInstance(document.getElementById("deleteLotModal")).show();
  }

  function animateRowTreeVanish(lotId) {
    var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var tr = Array.from(document.querySelectorAll("#lotsTableBody tr")).find(function (r) {
      return r.dataset.lotId === lotId;
    });
    if (!tr || reduced) return Promise.resolve();

    var h = Math.max(58, Math.round(tr.getBoundingClientRect().height));
    tr.innerHTML = "";
    var td = document.createElement("td");
    td.colSpan = 7;
    td.className = "prune-cell";

    var stage = document.createElement("div");
    stage.className = "prune-stage";
    stage.style.height = h + "px";

    var lbl = document.createElement("span");
    lbl.className = "prune-label";
    lbl.textContent = "Pruning " + lotId + " & genealogy branch...";

    var ns = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 420 44");
    svg.setAttribute("class", "branch-svg");
    svg.setAttribute("aria-hidden", "true");

    function mk(tag, attrs) {
      var el = document.createElementNS(ns, tag);
      Object.keys(attrs).forEach(function (k) { el.setAttribute(k, String(attrs[k])); });
      return el;
    }

    svg.appendChild(mk("path", { d: "M 20 22 H 120", class: "branch-trunk" }));
    svg.appendChild(mk("path", { d: "M 120 22 C 175 22, 195 10, 260 10 H 335", class: "branch-line b1" }));
    svg.appendChild(mk("path", { d: "M 120 22 H 360", class: "branch-line b2" }));
    svg.appendChild(mk("path", { d: "M 120 22 C 175 22, 195 34, 260 34 H 315", class: "branch-line b3" }));
    svg.appendChild(mk("circle", { cx: 335, cy: 10, r: 4.5, class: "branch-node leaf" }));
    svg.appendChild(mk("circle", { cx: 360, cy: 22, r: 4.5, class: "branch-node leaf" }));
    svg.appendChild(mk("circle", { cx: 315, cy: 34, r: 4.5, class: "branch-node leaf" }));
    svg.appendChild(mk("circle", { cx: 120, cy: 22, r: 4.5, class: "branch-node joint" }));
    svg.appendChild(mk("circle", { cx: 20, cy: 22, r: 6, class: "branch-node root" }));

    stage.appendChild(lbl);
    stage.appendChild(svg);
    td.appendChild(stage);
    tr.appendChild(td);

    return new Promise(function (resolve) {
      setTimeout(function () {
        stage.classList.add("is-collapsing");
        setTimeout(resolve, 300);
      }, 680);
    });
  }

  function injectDeleteButtons() {
    var rows = document.querySelectorAll("#lotsTableBody tr[data-lot-id]");
    rows.forEach(function (tr) {
      var group = tr.querySelector(".actions-group");
      if (!group || group.querySelector(".btn-act-delete")) return;

      var lotId = tr.dataset.lotId;
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn-act btn-act-delete";
      btn.textContent = "Delete";
      btn.setAttribute("aria-label", "Delete lot " + lotId + " and its genealogy branch");
      btn.title = "Delete lot and linked genealogy branch";
      btn.addEventListener("click", function () { openDeleteModal(tr); });
      group.appendChild(btn);
    });
  }

  /* 3. Hook modal events & observe table updates */
  document.getElementById("confirmDeleteCheck").addEventListener("change", function (ev) {
    document.getElementById("confirmDeleteBtn").disabled = !ev.target.checked;
  });

  document.getElementById("deleteLotForm").addEventListener("submit", async function (ev) {
    ev.preventDefault();
    clearDeleteErr();
    if (!document.getElementById("confirmDeleteCheck").checked) {
      showDeleteErr("Please tick the confirmation checkbox first.");
      return;
    }

    var lotId = deleteState.lotId;
    var btn = document.getElementById("confirmDeleteBtn");
    btn.disabled = true;

    try {
      var res = await apiRequest("/lots/" + encodeURIComponent(lotId) + "?cascade=true", {
        method: "DELETE",
      });
      if (!res.ok) {
        var msg = (res.data && (res.data.message || res.data.error)) || ("HTTP " + res.status);
        showDeleteErr("Error (" + res.status + "): " + msg);
        btn.disabled = false;
        return;
      }

      bootstrap.Modal.getOrCreateInstance(document.getElementById("deleteLotModal")).hide();

      var deletedIds = (res.data && Array.isArray(res.data.deleted_lot_ids))
        ? res.data.deleted_lot_ids
        : [lotId];
      try {
        var raw = localStorage.getItem("mfg_cp03_lot_notes_v1");
        if (raw) {
          var store = JSON.parse(raw);
          deletedIds.forEach(function (id) { delete store[id]; });
          localStorage.setItem("mfg_cp03_lot_notes_v1", JSON.stringify(store));
        }
      } catch (e) { /* ignore */ }

      await animateRowTreeVanish(lotId);

      var summary = deletedIds.length > 1
        ? ("Deleted " + deletedIds.length + " lot(s): " + deletedIds.join(", "))
        : ("Lot " + lotId + " and its genealogy links were deleted.");

      if (typeof showStatus === "function") showStatus(summary, "success");
      if (typeof showSuccessToast === "function") {
        showSuccessToast("Lot Branch Deleted", deletedIds.length > 1 ? (deletedIds.length + " lots pruned") : lotId);
      }
      if (typeof loadLots === "function") await loadLots();
    } catch (err) {
      showDeleteErr("Delete failed: " + (err && err.message ? err.message : err));
      btn.disabled = false;
    }
  });

  var tbody = document.getElementById("lotsTableBody");
  if (tbody) {
    new MutationObserver(injectDeleteButtons).observe(tbody, { childList: true });
    injectDeleteButtons();
  }
})();
"""


@dev_delete_bp.get("/dev-lot-delete.js")
def serve_delete_ui_plugin():
    """Serve the matching Delete button/modal/animation JS from this same file."""
    return Response(
        FRONTEND_DELETE_JS,
        mimetype="application/javascript; charset=utf-8",
        headers={"Cache-Control": "no-store"},
    )