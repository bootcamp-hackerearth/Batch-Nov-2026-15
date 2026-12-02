# CLI Expense Tracker – User Stories

## US01 – Add an Expense

**User Story:**

As a user, I want to add an expense with an amount and description so that I can keep track of my spending.

**Acceptance Criteria:**
- User must be able to enter an expense amount.
- User must be able to provide an expense description.
- Expense details must be saved successfully.
- Invalid or negative amounts must be rejected.

## US02 – View All Expenses

**User Story:**

As a user, I want to view all my expenses so that I can monitor my spending history.

**Acceptance Criteria:**
- Display all saved expenses.
- Show the amount, description, and date of each expense.
- Display an appropriate message if no expenses exist.

## US03 – Delete an Expense

**User Story:**

As a user, I want to delete an expense so that I can remove incorrect or unwanted entries.

**Acceptance Criteria:**
- User must be able to select an expense to delete.
- The selected expense must be removed successfully.
- Display a confirmation message after deletion.
- Display an error message if the expense does not exist.

## US04 – Categorize Expenses

**User Story:**

As a user, I want to assign categories to my expenses so that I can organize and track my spending.

**Acceptance Criteria:**
- User must be able to select a category for an expense.
- Each expense must retain its assigned category.
- Display the category when viewing expenses.
- Support common categories such as Food, Travel, Shopping, and Bills.

## US05 – View Total Expenses

**User Story:**

As a user, I want to view my total expenses so that I can understand how much I have spent.

**Acceptance Criteria:**
- Calculate the sum of all saved expenses.
- Display the total expense amount.
- Update the total whenever an expense is added or deleted.
- Display zero if no expenses exist.

---

## Summary

| ID | User Story | Priority |
|---|---|---|
| US01 | Add an Expense | High |
| US02 | View All Expenses | High |
| US03 | Delete an Expense | Medium |
| US04 | Categorize Expenses | Medium |
| US05 | View Total Expenses | High |