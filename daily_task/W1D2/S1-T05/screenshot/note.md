# Agile & Scrum Practical – CLI Expense Tracker

## 1. Scrum Roles

### Product Owner (PO)

- Defines product vision and requirements.
- Maintains and prioritizes the Product Backlog.
- Represents stakeholders and customers.

### Scrum Master

- Facilitates Scrum events.
- Removes blockers for the team.
- Ensures Scrum practices are followed.

### Developers

- Design, develop, test, and deliver product increments.
- Self-organize to complete Sprint goals.
- Collaborate to achieve the Sprint objectives.

---

## 2. Scrum Events

### Sprint

A fixed time-box during which the team delivers a product increment.

### Sprint Planning

The team selects backlog items and defines the Sprint Goal.

### Daily Scrum (Stand-up)

A 15-minute meeting to discuss progress, plans, and blockers.

### Sprint Review

Demonstration of completed work to stakeholders for feedback.

### Sprint Retrospective

Discussion on what went well, what can be improved, and action items for the next Sprint.

---

# 3. User Stories for CLI Expense Tracker

## Story 1: Add Expense

**As a user,** I want to add an expense so that I can track my spending.

### Acceptance Criteria

- User can enter amount, category, date, and description.
- Expense amount must be greater than zero.
- Expense is saved successfully.
- Confirmation message is displayed.
- Invalid inputs display an appropriate error message.

---

## Story 2: View Expenses

**As a user,** I want to view all expenses so that I can review my spending history.

### Acceptance Criteria

- System displays all recorded expenses.
- Expenses show amount, category, date, and description.
- Records are displayed in a readable format.
- Message appears if no expenses are found.

---

## Story 3: Filter Expenses by Category

**As a user,** I want to filter expenses by category so that I can analyze spending patterns.

### Acceptance Criteria

- User can provide a category name.
- Matching expenses are displayed.
- Only expenses belonging to the selected category are shown.
- Message appears if no matching records are found.

---

## Story 4: Delete Expense

**As a user,** I want to delete an expense so that I can remove incorrect entries.

### Acceptance Criteria

- User can select an expense by ID.
- System asks for confirmation before deletion.
- Selected expense is removed after confirmation.
- Confirmation message is displayed.
- Error message appears if the expense ID does not exist.

---

## Story 5: Monthly Summary

**As a user,** I want to view my monthly spending summary so that I can manage my budget.

### Acceptance Criteria

- Total expenses for the selected month are calculated.
- Summary is displayed by category.
- Overall monthly total is shown.
- Zero is displayed if no expenses exist for the selected month.

---
