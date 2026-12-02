# W1D2 — CLI Expense Tracker User Stories (`S1-T05`)

## US-01: Add a New Expense
- **Story:** As a CLI user, I want to add an expense with an amount, category, date, and note so that I can record my daily spending.
- **Status:** Done
- **Acceptance Criteria:**
  - **Given** valid inputs (`amount > 0`, non-empty `category`, valid `YYYY-MM-DD` date), **when** I run `expense add --amount 250 --category Food --note "Lunch"`, **then** the expense is saved and an ID is shown.
  - **Given** an amount `<= 0`, **when** I run `expense add`, **then** the CLI shows an error message and does not save it.

## US-02: View All Recorded Expenses
- **Story:** As a CLI user, I want to list all saved expenses in a readable table so that I can review my spending history.
- **Status:** Doing
- **Acceptance Criteria:**
  - **Given** saved expenses exist, **when** I run `expense list`, **then** all entries are displayed with ID, date, category, amount, and note.
  - **Given** no expenses exist yet, **when** I run `expense list`, **then** the CLI displays `"No expenses found"` without crashing.

## US-03: Filter Expenses by Category or Month
- **Story:** As a CLI user, I want to filter expenses by category or month so that I can inspect spending in a specific area.
- **Status:** Todo
- **Acceptance Criteria:**
  - **Given** expenses exist in different categories, **when** I run `expense list --category Food`, **then** only `Food` expenses are shown.
  - **Given** expenses exist across different months, **when** I run `expense list --month 2026-11`, **then** only November 2026 entries are shown.

## US-04: View Category-Wise Spending Summary
- **Story:** As a CLI user, I want to view total spending grouped by category so that I know where most of my money goes.
- **Status:** Backlog
- **Acceptance Criteria:**
  - **Given** expenses exist in multiple categories, **when** I run `expense summary`, **then** the CLI displays each category's subtotal and the overall total.
  - **Given** no expenses exist, **when** I run `expense summary`, **then** the total shows `0.00` without errors.

## US-05: Delete an Expense by ID
- **Story:** As a CLI user, I want to delete a mistaken expense entry by its ID so that my spending records stay accurate.
- **Status:** Backlog
- **Acceptance Criteria:**
  - **Given** an existing expense ID, **when** I run `expense delete 3`, **then** entry `3` is deleted and a confirmation message is shown.
  - **Given** a non-existent ID, **when** I run `expense delete 999`, **then** the CLI shows `"Expense ID 999 not found"` without changing any saved data.