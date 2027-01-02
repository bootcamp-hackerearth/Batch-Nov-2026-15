# W7D3 (S3-T22) — Responsive Design & Media Queries

**Date:** 2026-12-31  
**Cohort:** UST `Batch-Nov-2026-15`, Pod 15  
**Project:** MFG-CP-03 (`production_traceability_lot_genealogy`)  
**Branch:** `faiz_pod15_sprint3` *(workbook pattern: `day33-responsive / feature/responsive-layout`)*

## Key Concepts (in simple steps)
1. **Viewport meta tag comes first:** `<meta name="viewport" content="width=device-width, initial-scale=1.0">` tells mobile browsers to match CSS pixels to the device screen width instead of zooming out a desktop-sized canvas.
2. **Media query anatomy:** A CSS `@media` rule combines an optional media type (`screen`, `print`) with feature conditions such as `(min-width: 768px)` or `(prefers-reduced-motion: reduce)`. Styles inside apply only when the condition matches.
3. **Mobile-first (`min-width`) vs. desktop-first (`max-width`):** Mobile-first CSS puts the simple single-column layout outside any media query (base styles for narrow phones), then progressively adds `min-width` overrides for tablets (`768px`), laptops (`992px`), and wide desktops (`1200px`). Bootstrap 5.3 uses the same mobile-first tier system (`xs: 0`, `sm: 576px`, `md: 768px`, `lg: 992px`, `xl: 1200px`, `xxl: 1400px`).
4. **Preventing horizontal overflow:** Narrow screens (`375px`) often break from fixed pixel widths, long unbroken IDs (like 36-char UUIDs), or wide tables. Combining `box-sizing: border-box`, `min-width: 0` on Grid/Flex children, `overflow-wrap: anywhere` on long codes, and an `overflow-x: auto` wrapper around data tables keeps horizontal scrolling contained inside the table instead of stretching the whole page.
5. **User-preference media features:** Responsive CSS goes beyond screen width — `@media (prefers-reduced-motion: reduce)` honors OS motion settings by turning off transitions and animations.

## Doubts Listed & Resolved
- **Why test `375px`, `768px`, and `1280px` specifically?**  
  *Resolved:* They represent three distinct shop-floor form factors: compact phones (`375px`, stacked layout), portrait tablets (`768px`, 2-column cards, Bootstrap `md`), and desktop/laptop monitors (`1280px`, sidebar + 4-column KPIs, above Bootstrap `xl`). Dragging the DevTools viewport edge slowly also catches layout breaks *between* those presets.
- **Does `overflow-x: hidden` on `body` properly fix overflow?**  
  *Resolved:* No — it hides clipped controls instead of fixing the root cause. Setting `min-width: 0` on Grid/Flex containers, using flexible widths (`%`, `fr`, `minmax(0, 1fr)`), and scrolling wide tables inside their own `.table-scroll` container keeps all data reachable.
- **Why did the W7D3 guided lab use `min-width` queries when our main SPA `styles.css` uses `max-width`?**  
  *Resolved:* Both work, and `min-width` mobile-first rules follow MDN and Bootstrap 5.3 best practices because phones load the leanest base rules without undoing desktop layout styles first.

## Practical MFG-CP-03 Example
On an industrial tablet (`768px`) or phone (`375px`), an operator checking **Lots** needs KPI cards stacked or paired cleanly without horizontal page scrolling, while a quality reviewer on a desktop (`1280px`) benefits from the persistent left sidebar and 4-column KPI strip. Wrapping wide lot/shipment tables in a scrollable container lets columns like `Lot ID` (UUID) and `Actions` stay accessible at `375px`.

## How This Applies in MFG-CP-03
- **S3-T23:** Standalone mobile-first dashboard lab (`daily_tasks/W7D3/S3T23/`) where base CSS targets phones, `@media (min-width: 768px)` expands KPIs and lower panels to 2 columns, `@media (min-width: 992px)` moves navigation into a sticky left sidebar, and `@media (min-width: 1200px)` widens KPIs to 4 columns — with zero page-level overflow at `375`, `768`, and `1280px`.
- **S3-T24:** Wires the responsive **Shipments** view (`#view-shipments`) to `POST /api/v1/shipments` inside the single-page console with HTML5 validation and mobile-safe multi-line shipment items.