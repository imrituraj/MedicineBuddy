# Generic Medicine Comparison System - Prototype

This folder contains a prototype implementation of the database schema and fuzzy matching logic for the Generic Medicine Comparison System.

## Files
- `prototype.py`: The main Python script demonstrating SQLite schema and Fuzzy Matching.
- `requirements.txt`: List of dependencies.

## Setup & Running (Windows MSYS2/MinGW)

I have created a virtual environment for you in `.venv`.

To run the prototype:

1.  **Activate the virtual environment** (optional, or use direct path):
    ```bash
    source .venv/bin/activate
    ```
2.  **Run the script**:
    ```bash
    python prototype.py
    ```

**Or run directly using the venv python executable:**
```bash
.venv/bin/python.exe prototype.py
```

## Dependencies
- `rapidfuzz`: For fuzzy string matching.
- `sqlite3`: Standard library for database.
