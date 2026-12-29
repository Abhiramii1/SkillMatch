# SkillMatch — Internship Matching & Application Tracker

SkillMatch is a Windows desktop application that helps students compare their skills with internship requirements and organize their application pipeline.

## Features
- Student profile and comma-separated skill management
- Internship catalogue with keyword search
- Transparent skill-match percentage
- Matched and missing skill identification
- Application tracking with status updates
- Persistent local SQLite database

## Technology
- Python 3
- Tkinter (desktop GUI)
- SQLite
- Python `unittest`

## Run
Tkinter and SQLite are included with most standard Windows Python installations.

```powershell
python app/main.py
```

## Run tests
```powershell
python -m unittest discover -s tests -v
```

## Data and limitations
The initial internship catalogue contains sample opportunities for demonstration. They are not live vacancies and should not be represented as verified openings. Match scores are based on exact skill-name overlap; they are a simple decision-support indicator, not a hiring prediction. Data is stored locally in `skillmatch.db`.

## Project structure
```text
SkillMatch/
├── app/
│   └── main.py
├── tests/
│   └── test_skillmatch.py
├── README.md
└── .gitignore
```
