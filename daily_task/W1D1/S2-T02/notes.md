# S1-T02 – Git & GitHub Practical Implementation

## 1. Install & Configure Git

Git and VS Code are used for version control and development. Git is configured with the developer's name and email.

```bash
git config --global user.name "Muhammed Faiz"
git config --global user.email "faiz@gmail.com"
git config --global --list
```

## 2. Clone the Shared Repository

Clone the Pod 15 repository to the local machine.

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
cd Batch-Nov-2026-15
```

**Screenshot:**

![Repository Clone](screenshots/clone.png)

## 3. Switch to Your Branch

Fetch the latest remote branches and switch to the assigned individual branch.

```bash
git fetch origin
git switch --track origin/faiz_pod15_sprint1
```

Verify the current branch:

```bash
git branch
```

**Screenshot:**

![Branch Switching](screenshots/branch.png)

## 4. Make Changes & Commit

Create or update the required assignment files. Stage and commit the changes.

```bash
git add .
git commit -m "Add S1-T02 Git practical implementation"
git status
```

**Screenshot:**

![Commit Changes](screenshots/commit.png)

## 5. Push Changes to GitHub

Push the committed changes to the individual remote branch.

```bash
git push -u origin faiz_pod15_sprint1
```


## 6. Pull Request

A Pull Request allows team members to review proposed changes before merging them into the shared project.

Steps:

1. Open the Pod 15 repository on GitHub.
2. Navigate to the Pull Requests section.
3. Select New Pull Request.
4. Choose `main` as the base branch and `faiz_pod15_sprint1` as the compare branch.
5. Review the changes and create the Pull Request.
6. Merge the changes after approval, following the team's workflow.

## 7. Application in MFG-CP-03

1. GitHub stores the shared Production Traceability and Lot Genealogy project.
2. Pod members use separate branches to develop their assigned modules.
3. Commits maintain a history of changes made to the application.
4. Push operations upload completed work for review.
5. Pull Requests allow team members to review and integrate contributions.
6. Pull operations help developers stay updated with changes made by other members.

## Conclusion

Git and GitHub provide version control and collaboration features that help multiple developers work on a shared application. Branching, committing, pushing and pull requests help maintain an organised development workflow.