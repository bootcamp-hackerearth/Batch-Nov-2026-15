# W1D2 — Agile & Scrum Essentials (`S1-T04`)

## 1. What It Is & Why It Is Used
- **Agile** is an iterative way of building software in small, usable increments instead of waiting months to deliver everything at once. It prioritizes working software, customer feedback, and adapting quickly when requirements change.
- **Scrum** is a lightweight Agile framework that organizes work into fixed time-boxed cycles called **Sprints** (1 to 3 weeks). It gives small teams clear roles, transparent task boards, and regular checkpoints so blockers surface early.

## 2. Key Scrum Roles, Artifacts & Events
- **Scrum Roles:**
  - **Product Owner (PO):** Defines *what* to build, manages the Product Backlog, and sets priority based on business value.
  - **Scrum Master:** Facilitates Scrum events, removes blockers, and helps the team follow Scrum practices.
  - **Developers (Pod Members):** Design, build, test, and deliver the working increment during each Sprint.
- **Scrum Artifacts:**
  - **Product Backlog:** The ordered master list of all features, rules, and fixes needed for the product.
  - **Sprint Backlog:** The subset of backlog items selected for the current Sprint plus the plan to deliver them.
  - **Increment:** A working, tested piece of the product completed by the end of a Sprint.
- **Scrum Events:**
  - **Sprint Planning:** Team selects high-priority backlog items and breaks them into tasks for the Sprint.
  - **Daily Stand-up (15 min):** Quick daily sync answering three questions: *What did I finish yesterday? What am I doing today? What is blocking me?*
  - **Sprint Review:** Team demonstrates working features to stakeholders and gathers feedback.
  - **Sprint Retrospective:** Team reflects on *what went well, what didn't, and what to improve* in the next Sprint.
- **User Stories & Acceptance Criteria:**
  - **Format:** *As a [type of user], I want [an action/feature], so that [business value].*
  - **Acceptance Criteria (AC):** Testable `Given / When / Then` conditions that define when a story is truly **Done**.

## 3. Topic Summary (4 Key Points)
1. Agile delivers value in small, testable increments rather than a single big-bang release.
2. Scrum structures delivery through three roles (PO, Scrum Master, Developers), three artifacts (Product Backlog, Sprint Backlog, Increment), and four core events.
3. User stories keep development focused on user outcomes rather than purely technical tasks.
4. Clear Acceptance Criteria eliminate guesswork and directly translate into automated `pytest` test cases.

## 4. Doubts & Resolutions
- **Doubt:** How is a User Story different from a technical task?
  - **Resolution:** A User Story describes *who* needs a capability and *why* (for example, a Quality Engineer tracing a defective lot), while technical tasks are the coding steps needed to build it (such as writing `backward.py` and its unit tests).
- **Doubt:** Why do we write Acceptance Criteria before coding?
  - **Resolution:** Writing `Given / When / Then` conditions upfront clarifies edge cases (such as blocking consumption of a held lot) so developers and reviewers agree on "Done" before writing code.

## 5. Application in `MFG-CP-03` (Production Traceability & Lot Genealogy)
- Our Pre-Onboarding program runs across **four Sprints** (16 Nov 2026 – 25 Jan 2027), with an external review after each Sprint acting as our Sprint Review checkpoint.
- In **Sprint 1**, Pod 15 translates the 8 functional requirements (`F-01` to `F-08`) and 8 business rules (`R-01` to `R-08`) from the `MFG-CP-03` BRD into prioritized user stories on a GitHub Projects Kanban board (`Backlog`, `To Do`, `Doing`, `Done`).
- Each story serves a real shop-floor stakeholder: **Quality** (lot hold/release and backward trace), **Customer Service** (shipment visibility), and **Regulatory Affairs** (accurate recall scope reports).