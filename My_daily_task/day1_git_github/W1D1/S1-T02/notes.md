# Git & GitHub 

## 1. Install & Configure Git

Install Git and VS Code. Configure Git username and email.

```bash
git config --global user.name "vethavarshini"
git config --global user.email "vetha2005varshiniraj.com"

git config --global --list
```

## 2. Create Repository & Commits 

Create a project folder with `README.md` and `.gitignore`.

```bash
git init
git add .
git commit -m "Initial project setup"
git status
```

## 3. GitHub – Push & Clone 

Create a GitHub repository and connect it to the local repository.

```bash
git remote add origin <repository-url>
git branch -M main
git push -u origin main
```

Clone the repository:

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

**Screenshot:** ![`screenshots/clone.png`](screenshots/clone.png)

## 4. Branch 

Create a feature branch and make changes.

```bash
git switch -c vethavarshini_POD15_Sprint1
git add .
git commit -m "Added my separate branch"
git push -u origin vethavarshni_pod15_sprint1
```
**Screenshot:** ![`screenshots/branch.png`](screenshots/branch.png)

## 5. Pull Request

Open a Pull Request on GitHub, review and merge it, then delete the feature branch.

git switch main
git pull origin main
git branch -d vethavarshini_pod15_sprint1
git push origin --delete vethavarshini_pod15_sprint1