# Git & GitHub Fundamentals

## Topic Overview

Git is a distributed version control system used to track changes in source code. It allows developers to maintain different versions of a project and collaborate efficiently.

GitHub is a cloud-based platform used to host Git repositories, share code and collaborate with other developers.

---

## Key Terms

### Repository (Repo)

A repository is a storage location that contains project files and their version history.

**Purpose:**
- To store and organise source code.
- To track changes made to project files.
- To collaborate with team members.

**Example:**

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

---

### Commit

A commit is a saved snapshot of changes made to the project.

**Purpose:**
- To maintain a history of changes.
- To identify what changes were made and when.
- To make it easier to track and revert modifications.

**Example:**

```bash
git add .
git commit -m "Add Git fundamentals notes"
```

**Screenshot:** `screenshots/commit.png`

---

### Branch

A branch is an independent line of development within a repository.

**Purpose:**
- To work on individual tasks without directly modifying the main branch.
- To allow multiple developers to work simultaneously.
- To keep feature development organised.

**Example:**

```bash
git switch -c dark-faiz_pod15_sprint1
```

**Screenshot:** `screenshots/branch.png`

---

### Clone

Cloning creates a local copy of a remote repository on your computer.

**Purpose:**
- To access project files locally.
- To make changes and test code on your machine.
- To contribute to a shared project.

**Example:**

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

---

### Push

Push uploads local commits to a remote repository on GitHub.

**Purpose:**
- To share completed work with team members.
- To back up local changes remotely.
- To make contributions available for review.

**Example:**

```bash
git push -u origin dark-faiz_pod15_sprint1
```

**Screenshot:** `screenshots/push.png`

---

### Pull

Pull downloads and integrates the latest changes from a remote repository into the current local branch.

**Purpose:**
- To keep the local repository updated.
- To receive changes made by other team members.
- To reduce conflicts when collaborating.

**Example:**

```bash
git pull origin main
```

---

### Staging

Staging is the process of selecting modified files that should be included in the next commit.

**Purpose:**
- To control which changes are saved in a commit.
- To review changes before committing.

**Example:**

```bash
git add .
```

---

### Merge

Merging combines changes from one branch into another branch.

**Purpose:**
- To integrate completed features.
- To combine contributions from different team members.
- To bring reviewed changes into the main project.

**Example:**

```bash
git switch main
git merge dark-faiz_pod15_sprint1
```

---

## Practical Example from MFG-CP-03

### Steps

**1. Clone the shared repository**

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

**2. Navigate into the repository**

```bash
cd Batch-Nov-2026-15
```

**3. Create and switch to an individual branch**

```bash
git switch -c dark-faiz_pod15_sprint1
```

**4. Make changes to the project files.**

For example, add Git and GitHub fundamentals notes to the assigned folder.

**5. Stage the changes**

```bash
git add .
```

**6. Commit the changes**

```bash
git commit -m "Add S1-T01 Git and GitHub notes"
```

**7. Push the branch to GitHub**

```bash
git push -u origin dark-faiz_pod15_sprint1
```

**Screenshot:** `screenshots/push.png`

---

## Where Will Git and GitHub Be Used in MFG-CP-03?

1. The Production Traceability and Lot Genealogy project will be maintained in a shared Git repository.
2. Different pod members can work on separate features such as lot management, serial number generation and shipment tracking.
3. Individual branches allow developers to work independently without directly affecting the main branch.
4. Commits help maintain a record of changes made to different project modules.
5. Push and pull operations allow team members to share work and stay updated.
6. Merge operations integrate completed and reviewed features into the shared application.

---

## Conclusion

Git and GitHub are essential tools for collaborative software development. Git manages source code changes and version history, while GitHub provides a platform for sharing repositories and coordinating development among team members.