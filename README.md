# Wordle Game - Python

A desktop Wordle-style game developed in **Python using Tkinter** as part of the Python Programming course.

## Features
- Wordle-style six-attempt gameplay
- Easy, medium, hard, and extreme difficulty options
- On-screen keyboard with color feedback
- Dictionary API validation for guesses
- Single-player and custom two-player modes
- Local win/loss/streak statistics

## Project Files
- `main.py` - main game program
- `easy.txt`, `medium.txt`, `hard.txt`, `extreme.txt` - word datasets included with the original project
- `requirements.txt` - external Python dependency
- `Project_Report.docx` - project documentation

## Requirements
- Python 3
- Tkinter (normally included with standard Python installations)
- `requests`

Install the external dependency:
```bash
pip install -r requirements.txt
```

## How to Run
```bash
python main.py
```

## Note
The program can use an online dictionary API to validate guesses, so internet access may be needed for words not found in the local datasets.

## Course
Python Programming - Semester 2
