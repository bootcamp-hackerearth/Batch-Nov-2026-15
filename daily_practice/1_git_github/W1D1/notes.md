# W1D1 — Git & GitHub Fundamentals (`S1-T01`)

## 1. What It Is & Why It Is Used
- **Git** is a distributed version control system installed locally on my machine. It tracks every change made to files over time so I can inspect history, undo mistakes, and work on features safely without breaking working code.
- **GitHub** is a cloud hosting platform for Git repositories. It lets a team share code, review changes through Pull Requests (PRs), track issues/boards, and maintain a single source of truth.

## 2. Key Terms & Files
- **Repository (`repo`):** A project folder tracked by Git (contains a hidden `.git` folder).
- **Working Directory -> Staging Area -> Local Repo -> Remote Repo:**
  - `git add <file>` moves changes into the staging area.
  - `git commit -m "..."` saves a snapshot in the local repository.
  - `git push` uploads local commits to GitHub; `git pull` downloads remote updates.
- **Branch (`git checkout -b <name>`):** An isolated line of development so new work does not break `main`.
- **Pull Request (PR) & Merge:** Requesting teammates to review a feature branch before merging it into `main`.
- **`.gitignore`:** A file listing files/folders Git must ignore (such as `.env`, `venv/`, `__pycache__/`).

## 3. Topic Summary (4 Key Points)
1. Git records snapshots (commits) locally, allowing safe experimentation and rollback.
2. Branches isolate individual or daily work from the stable `main` branch.
3. GitHub connects local repositories to a shared remote where PRs enforce code review before merging.
4. Keeping secrets (`.env`) and environment folders (`venv/`) out of Git via `.gitignore` prevents security leaks and repo bloat.

## 4. Doubts & Resolutions
- **Doubt:** What happens if I create a branch locally and run `git push` right away?
  - **Resolution:** Git rejects a bare `git push` on a new local branch until you link it to the remote once using `git push -u origin <branch-name>`.
- **Doubt:** How do I avoid pushing daily practice work into the team's `main` branch?
  - **Resolution:** Keep all personal daily practice commits on `RajnishK_pod15_sprint1_practice` and only raise PRs to `main` when merging approved team deliverables.

## 5. Application in `MFG-CP-03` (Production Traceability & Lot Genealogy)
- In `MFG-CP-03`, five Pod 15 members build models, traceability algorithms (`F-01`–`F-08`), business rules (`R-01`–`R-08`), APIs, and UI layers in parallel.
- Using feature/day branches (`day1-git-github`, `feature/repo-setup`, and personal practice branches) prevents teammates from overwriting each other's files, keeps audit history clear for External Reviews, and ensures `main` always stays runnable.