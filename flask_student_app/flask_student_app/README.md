# Student Performance Prediction System — Flask

A full-stack AI-based Student Performance Prediction System built with Python Flask.

## Features

- **Authentication**: Secure login system with session management
- **Degree programs**: BA, BCA, BCOM, BBA with their own subject sets
- **Student management**: Add, edit, delete students with degree-specific marks
- **ML Prediction**: Logistic regression (built with NumPy) predicts Pass/Fail + Grade
- **Class-wise view**: Students grouped by degree on the Students page
- **Dashboard**: Pass rate, average scores, degree-wise charts (Chart.js)
- **AI Assistant**: Ask natural language questions about student data (requires OpenAI API key)

## Setup

### 1. Clone / extract the project
```bash
cd flask_student_app
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env — set SECRET_KEY and optionally OPENAI_API_KEY
```

### 5. Run the app
```bash
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Authentication

The application includes a secure login system. Use these demo credentials:

- **Admin**: `admin` / `admin123`
- **Teacher**: `teacher` / `teacher123`

All pages require authentication. After logging in, you'll have access to the full dashboard and student management features.

## Database

By default the app uses **SQLite** (`students.db` in the project folder) — no setup needed.

To use PostgreSQL, set `DATABASE_URL` in `.env`:
```
DATABASE_URL=postgresql://user:password@localhost:5432/student_db
```

## ML Model

The logistic regression is trained on ~200 synthetic samples representing known pass/fail outcomes, plus real student data from the database (weighted 3x). Features used:
- **Normalized percentage** (average of all subject marks / 100)
- **Normalized attendance** (attendance / 100)

Grade scale: A ≥ 75%, B ≥ 60%, C ≥ 50%, D < 50%

## VS Code Tips

Install the **Python** extension, then open the Command Palette and select:
`Python: Select Interpreter` → choose your `venv`.

Set a launch config in `.vscode/launch.json`:
```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Flask",
      "type": "python",
      "request": "launch",
      "module": "flask",
      "args": ["run", "--debug"],
      "env": { "FLASK_APP": "app.py", "FLASK_ENV": "development" }
    }
  ]
}
```
