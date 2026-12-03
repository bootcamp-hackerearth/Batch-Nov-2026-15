# Agile & Scrum Essentials – Personal Notes

## 1. What is Agile?

- Agile is an iterative and flexible approach to software development.
- It focuses on delivering working software in small increments.
- It encourages continuous feedback and improvement.
- It supports changing requirements even during development.
- It promotes teamwork and customer collaboration.

**Why use Agile?**
- Deliver software faster.
- Adapt to changing requirements.
- Identify problems early.
- Improve product quality through continuous feedback.

## 2. What is Scrum?

- Scrum is an Agile framework used to manage and develop complex projects.
- Work is divided into short iterations called **Sprints**.
- Each Sprint produces a potentially usable product increment.
- Teams collaborate regularly to track progress and solve problems.

**Agile vs Scrum**

| Agile | Scrum |
|---|---|
| Development philosophy/approach | Agile framework |
| Focuses on flexibility | Focuses on structured teamwork |
| Includes different methodologies | Uses Sprints and defined events |
| Broad set of principles | Specific roles, events and artifacts |

## 3. Scrum Roles

Scrum has three main accountabilities:

### 1. Product Owner
- Defines product goals and requirements.
- Manages and prioritizes the Product Backlog.
- Ensures the team delivers business value.

### 2. Scrum Master
- Ensures Scrum is understood and followed.
- Helps remove obstacles faced by the team.
- Facilitates Scrum events.

### 3. Developers
- Design, develop and test the product.
- Work together to complete Sprint tasks.
- Deliver a working product increment.

## 4. Scrum Artifacts

### 1. Product Backlog
- A prioritized list of all required product features, improvements and fixes.
- Maintained by the Product Owner.

### 2. Sprint Backlog
- Contains selected Product Backlog Items for the current Sprint.
- Includes the plan to achieve the Sprint Goal.

### 3. Increment
- The completed, usable product functionality delivered during a Sprint.
- Must meet the Definition of Done.

## 5. Scrum Events

### 1. Sprint
- A fixed-length development cycle, usually 1–4 weeks.
- The team works towards a specific Sprint Goal.

### 2. Sprint Planning
- Conducted at the beginning of a Sprint.
- The team decides what work to complete and how to do it.

### 3. Daily Scrum
- A 15-minute daily meeting for Developers.
- Checks progress towards the Sprint Goal.
- Helps identify obstacles.

### 4. Sprint Review
- Conducted at the end of a Sprint.
- Demonstrates completed work to stakeholders.
- Collects feedback for future improvements.

### 5. Sprint Retrospective
- The team discusses what went well and what needs improvement.
- Identifies actions to improve the next Sprint.

## 6. User Stories

- A User Story describes a feature from the user's perspective.
- It explains who needs a feature, what they need and why.

**Common format:**

```text
As a [user],
I want [feature],
So that [benefit].
```

**Example:**

```text
As a quality manager,
I want to trace a defective component lot,
So that I can identify affected products and shipments.
```

## 7. Product Backlog Prioritization

- Product Backlog Items are arranged according to their importance and value.
- High-priority requirements are generally implemented first.
- The Product Owner is accountable for Product Backlog management.

**Example priorities:**

| Priority | Feature |
|---|---|
| High | Lot management |
| High | Production traceability |
| Medium | Shipment management |
| Medium | Recall report |
| Low | UI improvements |

## 8. Estimation in Agile

Estimation helps the team understand the effort required to complete tasks.

### Story Points
- A unit used to estimate the relative effort of a User Story.
- Considers complexity, effort and uncertainty.
- It is not directly equal to hours.

**Example:**

| Task | Story Points |
|---|---:|
| Create login page | 2 |
| Implement lot management | 5 |
| Develop traceability API | 8 |

### Planning Poker
- A collaborative estimation technique.
- Team members independently select estimates.
- Estimates are discussed until the team reaches a shared understanding.

## 9. Definition of Done (DoD)

Definition of Done describes the conditions that must be satisfied before work is considered complete.

**Example:**
- Code implementation completed.
- Unit tests passed.
- Code reviewed.
- Integration tested.
- Documentation updated.

## 10. Important Agile Terminologies

| Term | Meaning |
|---|---|
| Sprint | Fixed-length development cycle |
| Backlog | List of pending work |
| User Story | Requirement from user's perspective |
| Epic | Large requirement divided into smaller stories |
| Story Points | Relative effort estimation |
| Increment | Completed usable functionality |
| Velocity | Amount of work completed in a Sprint |
| Burndown Chart | Shows remaining work during a Sprint |
| Blocker | Issue preventing progress |
| Retrospective | Meeting to improve team performance |


## 14. Where Can We Use Agile & Scrum in Our Project?

**Project: Manufacturing Shop Floor Execution – Production Traceability & Lot Genealogy**

1. **Sprint Planning:** Divide development into phases such as database design, lot management, serial registration, shipment management and traceability APIs.
2. **User Stories:** Define requirements such as "As a quality manager, I want to trace a defective lot to identify affected products and customers."
3. **Task Assignment:** Distribute backend APIs, PostgreSQL database design, frontend development and testing among team members.
4. **Daily Scrum:** Discuss completed tasks, upcoming work and blockers, such as issues with lot splitting, merging or genealogy links.
5. **Sprint Review & Retrospective:** Demonstrate completed features like forward/backward traceability and recall reports, collect feedback and identify improvements for the next Sprint.