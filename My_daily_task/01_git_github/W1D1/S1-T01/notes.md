# Git & GitHub Fundamentals

## Topic Overview

Git is a distributed version control system used to track changes in source code. GitHub is a cloud-based platform used to store Git repositories and collaborate with team members.

---

## Key Terms

### Repository (Repo)

A repository is a storage location for project files and version history.

To manage source code, track changes, and collaborate with teams.

---

### Commit

A commit is a saved snapshot of project changes.

To maintain change history.

**Screenshot:** ![`screenshots/commit.png`](screenshots/commit.png)

---

### Branch

A branch is an independent line of development.

To work on features without affecting the main codebase.
 

**Example:**

```bash
git switch -c vethavarshini_pod15_sprint1
```

**Screenshot:** ![`screenshots/branch.png`](screenshots/branch.png)

---

### Clone

Cloning creates a local copy of a remote repository.

To work on project files on a local machine.


**Example:**

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

---

### Push

Push uploads local commits to the remote repository.

To share changes with the team.


**Example:**

```bash
git push
```

---

### Pull

Pull downloads the latest changes from the remote repository.

To keep the local repository up to date.


**Example:**

```bash
git pull
```

---

## Practical Example from MFG-CP-03

### Steps

**1. Create a branch**

```bash
git switch -c vethavarshini_POD15_sprint1
```

**2. Implement functionality.**

**3. Commit the changes**

```bash
git add .
git commit -m "Add a individual branch"
```

**4. Push the branch**

```bash
git push -u vethavarshini_pod15_sprint1
```

---
**Screenshot:** ![`screenshots/push.png`](screenshots/push.png)

**Where will it be used in MFG-CP-03?**  

1. The Production Traceability and Lot Genealogy project source code will be stored in a Git repository.
2. Every feature such as lot creation, serial generation, and traceability tracking will be committed separately.
3. Features like lot tracking and shipment tracking can be developed in separate branches.
4. Pod members can clone the repository and contribute to development.
5. Completed features will be pushed to the repository for review.
