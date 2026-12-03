# Git & GitHub Fundamentals – Personal Notes

## 1. What is Git?

- Git is a **Distributed Version Control System (VCS)**.
- It tracks changes made to files over time.
- It helps developers maintain different versions of a project.
- Multiple developers can work on the same project without overwriting each other's work.
- Git works locally on our computer.

**Why use Git?**

- Track code changes.
- Restore previous versions.
- Create branches for new features.
- Collaborate with other developers.

## 2. What is GitHub?

- GitHub is a cloud-based platform for hosting Git repositories.
- It allows developers to store and share code online.
- It supports collaboration through pull requests, issues, and code reviews.
- It provides a remote backup of our projects.

**Git vs GitHub**

| Git                  | GitHub                       |
| -------------------- | ---------------------------- |
| Version control tool | Cloud-based hosting platform |
| Works locally        | Works online                 |
| Tracks file changes  | Hosts Git repositories       |
| Command-line tool    | Web-based platform           |

## 3. Important Git Terminologies

- **Repository (Repo):** A project folder tracked by Git.
- **Commit:** A saved snapshot of project changes.
- **Branch:** An independent line of development.
- **Merge:** Combining changes from different branches.
- **Clone:** Copying a remote repository to a local computer.
- **Push:** Uploading local commits to a remote repository.
- **Pull:** Fetching and integrating remote changes.
- **Fetch:** Downloading remote updates without merging them.
- **HEAD:** A reference to the current commit or branch position.
- **Remote:** A reference to a repository hosted elsewhere, usually GitHub.

## 4. Git Workflow

Git generally uses three main areas:

1. **Working Directory:** Where we create or modify files.
2. **Staging Area:** Where we prepare changes for the next commit.
3. **Local Repository:** Where committed changes are stored.

### Basic Workflow

```text
Working Directory
       |
       | git add
       v
Staging Area
       |
       | git commit
       v
Local Repository
       |
       | git push
       v
Remote Repository (GitHub)
```

## 5. Important Git Commands

### Configuration

Set your Git username and email:

```bash
git config --global user.name "Your Name"
git config --global user.email "your@email.com"
```

Check configuration:

```bash
git config --list
```

### Repository Initialization

```bash
git init
```

Initializes a new Git repository.

### Check Repository Status

```bash
git status
```

Displays modified, staged, and untracked files.

### Add Files to Staging

```bash
git add filename
```

Add all changes:

```bash
git add .
```

### Commit Changes

```bash
git commit -m "Initial commit"
```

Saves staged changes with a descriptive message.

### View Commit History

```bash
git log
```

Short version:

```bash
git log --oneline
```

## 6. GitHub Repository Operations

### Clone a Repository

```bash
git clone <repository-url>
```

Downloads an existing GitHub repository to your computer.

### Connect a Local Repository to GitHub

```bash
git remote add origin <repository-url>
```

`origin` is the conventional name for the remote repository.

Check remote connections:

```bash
git remote -v
```

### Push Changes

```bash
git push -u origin main
```

Uploads local commits to the GitHub `main` branch.

After the initial upstream setup:

```bash
git push
```

### Pull Changes

```bash
git pull origin main
```

Downloads and integrates changes from the remote `main` branch.

## 7. Branching in Git

A branch allows developers to work on features independently without directly modifying the main branch.

### Create a Branch

```bash
git branch feature-login
```

### View Branches

```bash
git branch
```

### Switch Branch

```bash
git switch feature-login
```

### Create and Switch to a New Branch

```bash
git switch -c feature-login
```

### Merge a Branch

First switch to the target branch:

```bash
git switch main
```

Then merge:

```bash
git merge feature-login
```

### Delete a Branch

```bash
git branch -d feature-login
```

## 8. Pull Requests (PR)

A Pull Request is a GitHub feature used to propose changes from one branch into another.

**Pull Request Workflow:**

1. Create a feature branch.
2. Make changes to project files.
3. Stage and commit changes.
4. Push the feature branch to GitHub.
5. Open a Pull Request.
6. Review the changes.
7. Merge the Pull Request.
8. Delete the feature branch if it is no longer needed.

**Important:** A Pull Request is not a Git command. It is a collaboration feature provided by GitHub.

## 9. README.md

- README.md is the main documentation file of a repository.
- It explains what the project does and how to use it.
- GitHub automatically displays it on the repository homepage.

Common sections:

- Project Title
- Description
- Features
- Installation Instructions
- Usage
- Technologies Used
- Author

## 10. .gitignore

- `.gitignore` is a configuration file that tells Git which untracked files or directories to ignore.
- It prevents unnecessary files from being included in commits.

Example:

```gitignore
# Python
__pycache__/
*.pyc

# Node.js
node_modules/

# Environment variables
.env

# IDE
.vscode/

# Build files
bin/
obj/
```

**Note:** `.gitignore` does not automatically remove files that are already tracked by Git.

## 11. Merge Conflicts

A merge conflict occurs when Git cannot automatically combine changes from different branches.

**How to resolve:**

1. Open the conflicting file.
2. Identify the conflicting changes.
3. Edit the file and keep the required code.
4. Remove conflict markers.
5. Stage the resolved file.
6. Commit the resolution if required.

Common conflict markers:

```text
<<<<<<< HEAD
Current branch changes
=======
Incoming branch changes
>>>>>>> feature-login
```

## 12. Important Differences to Remember

| Commands     | Purpose                        |
| ------------ | ------------------------------ |
| `git add`    | Stage changes                  |
| `git commit` | Save changes locally           |
| `git push`   | Upload commits                 |
| `git pull`   | Download and integrate changes |
| `git fetch`  | Download remote updates        |
| `git clone`  | Copy a remote repository       |
| `git merge`  | Combine branches               |
| `git status` | Check current changes          |

---

Where will it be used in MFG-CP-03?

1. Version Control: Track changes in backend, frontend, database and configuration files.
2. Team Collaboration: Allow multiple developers to work on different modules independently.
3. Branching: Create separate branches for features like lot management, serial numbers and traceability APIs.
4. Code Review: Use Pull Requests to review and approve code before merging into the main branch.
5. Backup & History: Store the project on GitHub and restore previous versions whenever required.
