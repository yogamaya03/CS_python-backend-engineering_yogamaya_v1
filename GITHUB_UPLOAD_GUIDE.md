# GitHub upload guide (Windows, beginner-friendly)

Nothing has been uploaded for you. These steps need your GitHub account.

## 0. Prerequisites (one-time)
1. A free GitHub account: https://github.com/signup
2. **Git for Windows**: https://git-scm.com/download/win (accept the defaults). Close and reopen Command Prompt, then check: `git --version`
3. Optional: GitHub CLI (https://cli.github.com) - only for the shortcut in step 5B.

## 1. Download and extract
1. Download `CS_python-backend-engineering_YourName_v1.zip`.
2. Right-click it -> **Extract All...** -> choose e.g. `C:\Users\<you>\Projects`.
3. You get one folder, `LibraryLendingAPI`, with `README.md` directly inside it (no extra nested folder). If you see `LibraryLendingAPI\LibraryLendingAPI`, use the inner one.

## 2. Before uploading (10 minutes - do not skip)
```
cd C:\Users\<you>\Projects\LibraryLendingAPI
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements-dev.txt
python -m pytest -v
```
You should see `30 passed`. Record what you really saw in `evidence-log.csv` (rows USER-01, USER-02), fill in `docs\AI_DISCLOSURE.md` and the `[STUDENT TO COMPLETE]` fields of the .docx, and rename the .docx replacing `YourName` with your name. Then **close/deactivate and delete** the `venv` folder and `data\library.db` if present (`.gitignore` also protects you):
```
deactivate
rmdir /s /q venv
del data\library.db
```

## 3. Create the repository
1. github.com -> **+** (top right) -> **New repository**.
2. Name: `CS_python-backend-engineering_YourName_v1` (use your name instead of `YourName`).
3. Visibility: **Public** is recommended. The brief needs a link the reviewer can open without special access; this project contains only fictional data and no secrets. (If you choose Private, you must invite the reviewer yourself, and the brief warns a locked link is the most common reason a submission is returned.)
4. Leave **all** "Initialize this repository" boxes (README, .gitignore, licence) **unticked**. Click **Create repository**.

## 4. Tell Git who you are (one-time)
```
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```
(To keep your email private, use the `...@users.noreply.github.com` address from GitHub -> Settings -> Emails.)

## 5A. Push with Git (replace `<username>` and the repo name)
```
cd C:\Users\<you>\Projects\LibraryLendingAPI
git init
git branch -M main
git add .
git status
git commit -m "Library Lending API - Project 1 v1"
git remote add origin https://github.com/<username>/CS_python-backend-engineering_YourName_v1.git
git push -u origin main
```
- `git status` should **not** list `venv/` or `data/library.db`. If it does, stop and delete them first.
- The first push opens a browser window to sign in to GitHub; approve it. (If asked for a password, GitHub needs a Personal Access Token: Settings -> Developer settings -> Personal access tokens.)

## 5B. Shortcut with GitHub CLI (alternative)
```
gh auth login
gh repo create CS_python-backend-engineering_YourName_v1 --public --source=. --push
```
(Run `git init`, `git add .` and `git commit -m "Library Lending API - Project 1 v1"` first, as above.)

## 5C. No-Git alternative (browser upload)
Open the empty repository -> **uploading an existing file** -> drag the *contents* of the `LibraryLendingAPI` folder (not `venv`) -> commit. GitHub uploads at most 100 files at once; this project has 47.

## 6. Check the repository page
Confirm you can see: `README.md`, `app/`, `tests/`, `scripts/`, `data/books.csv`, `docs/`, `evidence/`, `worksheets/`, `starter-kit/`, `requirements.txt`, `requirements-dev.txt`, `.gitignore`, `evidence-log.csv`, `file-index.csv`, the `.docx`, `SUBMISSION_GUIDE.md`. Confirm you do **not** see `venv/` or any `.db` file.

## 7. Get and test the link
Copy the address bar URL: `https://github.com/<username>/CS_python-backend-engineering_YourName_v1`. Open it in a private/incognito window - if it loads without signing in, reviewers can open it.

## 8. Submit
Sign in to your CareerSwami dashboard, paste the link into the submit box, add a line such as: "Python 3.14.11 on Windows; AI assistance disclosed in docs/AI_DISCLOSURE.md; optional stretch not attempted." Submit once. If your mentor uses Classroom turn-ins instead, see `SUBMISSION_GUIDE.md`. Problems: support@careerswami.com.

After feedback, commit fixes and name the next version `_v2`.
