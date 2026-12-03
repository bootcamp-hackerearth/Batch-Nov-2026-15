# S1-T05: W1D2 – Agile & Scrum Essentials (Guided Hands-On Exercise)

## 1. Scrum Roles & Events Review

### Scrum Roles
- **Product Owner (PO):** Owns the Product Backlog, defines user stories and acceptance criteria, and prioritizes features by business value.
- **Scrum Master:** Facilitates Scrum ceremonies, removes team blockers, and ensures adherence to Agile/Scrum practices.
- **Developers:** Cross-functional team members who estimate, build, test, and deliver shippable increments each Sprint.

### Scrum Events
- **Sprint Planning:** Team selects high-priority backlog items for the Sprint and defines the Sprint Goal.
- **Daily Stand-up (15 min):** Quick sync covering *What I completed yesterday*, *What I am doing today*, and *Any blockers*.
- **Sprint Review:** Demo completed increment to stakeholders and gather feedback.
- **Sprint Retrospective:** Team reflects on *What went well*, *What didn't*, and *Action items* for the next Sprint.

---

## 2. CLI Expense Tracker — User Stories & Acceptance Criteria

### Story 1: Add an Expense
- **User Story:** As a CLI user, I want to add a new expense with amount, category, and date so that I can record my daily spending.
- **Acceptance Criteria:**
  - Running `expense add --amount 250 --category Food --date 2026-11-17` saves the entry and prints a confirmation ID.
  - Negative or zero amounts are rejected with a clear validation error message.
  - Missing `--date` defaults to today's date.

### Story 2: List All Expenses
- **User Story:** As a CLI user, I want to list all recorded expenses in a formatted table so that I can review my spending history.
- **Acceptance Criteria:**
  - Running `expense list` displays ID, Date, Category, and Amount aligned in columns.
  - If no expenses exist, displays `"No expenses recorded yet."` without crashing.

### Story 3: Filter Expenses by Category or Month
- **User Story:** As a CLI user, I want to filter expenses by category or month so that I can analyze specific spending areas.
- **Acceptance Criteria:**
  - Running `expense list --category Food` shows only matching rows and a filtered subtotal.
  - Running `expense list --month 2026-11` returns only November 2026 entries.

### Story 4: Delete an Expense by ID
- **User Story:** As a CLI user, I want to delete an incorrect expense entry by ID so that my totals remain accurate.
- **Acceptance Criteria:**
  - Running `expense delete --id 3` removes record `3` and confirms deletion.
  - Providing a non-existent ID displays `"Expense ID not found"` with a non-zero exit status.

### Story 5: View Monthly Summary & Category Totals
- **User Story:** As a CLI user, I want to view a monthly summary grouped by category so that I can track my budget.
- **Acceptance Criteria:**
  - Running `expense summary --month 2026-11` outputs total spend per category and overall grand total.
  - Percentages per category sum to `100%`.

---

## 3. GitHub Projects Board Setup
- Created a GitHub Projects board with columns: **Backlog**, **To Do**, **Doing**, **Done**.
- Added all 5 CLI Expense Tracker user stories as cards with acceptance criteria in the description and moved completed stories to **Done**.

---

## 4. Mock Daily Stand-up & Short Retrospective

### Mock Daily Stand-up
- **Yesterday:** Reviewed Scrum roles, ceremonies, and user story format (`As a <role>, I want <goal>, so that <benefit>`).
- **Today:** Drafted 5 user stories with testable acceptance criteria for the CLI Expense Tracker and set up the 4-column GitHub Projects board (`Backlog`, `To Do`, `Doing`, `Done`).
- **Blockers:** None.

### Short Retrospective
- **What went well:** Writing Given/When/Then-style acceptance criteria made edge cases (negative amounts, missing IDs) immediately clear.
- **What to improve:** Break large reporting stories into smaller vertical slices before moving them to **Doing**.
- **Action item:** Apply the same structured user story and acceptance criteria template directly to `MFG-CP-03` (`F-01` through `F-08`) in `S1-T06`.