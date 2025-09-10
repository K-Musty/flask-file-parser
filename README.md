# File → Text API (Flask)

## What this does
- Accepts a PDF/DOCX/TXT upload
- Returns extracted plain text and paragraphs
- Simple web UI for quick testing

## Run locally
1) Install Python 3.10+  
2) Create a virtual environment  
   - macOS/Linux:  python3 -m venv .venv && source .venv/bin/activate  
   - Windows:      py -m venv .venv && .venv\Scripts\activate
3) Install deps:   pip install -r requirements.txt
4) Start:          python app.py  (opens on http://localhost:5000)
