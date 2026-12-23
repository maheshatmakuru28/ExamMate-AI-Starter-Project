# ExamMate AI

A beginner-friendly Flask website prototype for exam preparation and previous question papers.

## Features
- Home dashboard
- Upload and search previous question papers (PDF)
- Download uploaded papers
- Sample practice quiz with score and explanations
- Study assistant page with a structured study template

> Note: The assistant in this starter project is a template-based demo, not a live AI model. The project is ready for a later AI API integration. Do not publish API keys in GitHub.

## Requirements
- Python 3.10 or newer
- pip
- Git
- A GitHub account
- VS Code (recommended)

## Run locally
1. Open this folder in VS Code.
2. Create and activate a virtual environment:

   **Windows**
   ```bash
   py -m venv .venv
   .venv\\Scripts\\activate
   ```

   **macOS/Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app:
   ```bash
   python app.py
   ```
5. Open `http://127.0.0.1:5000` in your browser.

The SQLite database is created automatically when the app starts. Uploaded PDFs are stored in `papers/`.

## Push to GitHub
Create an empty repository on GitHub, then run these commands from this project folder:

```bash
git init
git add .
git commit -m "Initial ExamMate AI project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ExamMate-AI.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username. Do not upload `.env`, API keys, private student data, or copyrighted papers unless you have permission to share them.

## Next improvements
- Connect a real AI model securely through a backend API.
- Add login and student accounts.
- Add admin approval for uploaded papers.
- Add subject/semester filters and pagination.
- Add question extraction from PDFs and topic-wise quiz generation.
- Deploy the app using a Python-friendly hosting service.
