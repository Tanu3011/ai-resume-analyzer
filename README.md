# AI Resume Analyzer

Upload a resume (PDF/DOCX) and get instant feedback on ATS score, missing keywords,
grammar issues, and improvement suggestions — runs fully locally, no paid API required.

## How it works
- **ATS Score**: weighted score based on section completeness, keyword match vs. job
  description, formatting risks, and resume length.
- **Missing Keywords**: extracts key terms from the pasted job description and checks
  which ones are absent from the resume.
- **Grammar Check**: rule-based checks (passive voice, weak phrases, first-person
  pronouns, overly long sentences). Optionally upgrade to `language_tool_python` for
  full grammar/spell checking.
- **Suggestions**: rule-based recommendations generated from the above findings.

## Setup

1. Install Python 3.9+ if you don't have it.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. **(Optional but recommended)** Enable real AI-generated suggestions:
   - Get an API key from https://console.anthropic.com/ (Settings → API Keys)
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Open `.env` and paste your key in place of `sk-ant-your-key-here`
   - If you skip this step, the app still works fully — it automatically falls
     back to free rule-based suggestions.
5. Run the app:
   ```bash
   python app.py
   ```
6. Open your browser at **http://127.0.0.1:5000**

## Project structure
```
resume-analyzer/
├── app.py                      # Flask routes
├── parser.py                    # PDF/DOCX text extraction
├── ats_scorer.py                 # ATS scoring + keyword matching
├── grammar_check.py              # Grammar/writing quality checks
├── suggestions.py                # AI (Claude) suggestions, with fallback
├── rule_based_suggestions.py     # Free fallback suggestion generator
├── templates/
│   └── index.html                # Frontend UI
├── .env.example                  # Copy to .env and add your API key
├── uploads/                      # Temp storage (auto-created, deleted after analysis)
└── requirements.txt
```

## AI-generated suggestions (Claude API)
`suggestions.py` calls the Claude API (model: `claude-sonnet-4-6`) to generate
specific, resume-aware suggestions referencing your actual content — not generic
tips. If `ANTHROPIC_API_KEY` isn't set, or if the API call fails for any reason
(network issue, rate limit, etc.), it automatically and silently falls back to
`rule_based_suggestions.py` so the app never breaks.

**Cost note**: each analysis makes one API call (~1-2k input tokens, up to 1500
output tokens). Check current Claude pricing at https://www.anthropic.com/pricing
before heavy use.

## Upgrading grammar checking (optional)
The default grammar checker uses simple rules (no install needed). For much better
results:
1. Install Java (required by LanguageTool): https://www.java.com/download
2. `pip install language_tool_python`
3. Uncomment it in `requirements.txt`
4. Restart the app — it will auto-detect and use it instead of the rule-based fallback.

## Scanned resume support (OCR)
Scanned PDFs (photos/scans of a printed resume) have no real text layer — the
app automatically detects this and falls back to OCR (text recognition from
the image). This requires two extra **system-level** programs beyond the pip
packages (already in requirements.txt):

**1. Tesseract OCR**
- Windows: download installer from https://github.com/UB-Mannheim/tesseract/wiki
- Mac: `brew install tesseract`
- Linux: `sudo apt install tesseract-ocr`

**2. Poppler** (used to convert PDF pages to images)
- Windows: download from https://github.com/oschwartz10612/poppler-windows/releases,
  then add the `bin` folder to your PATH
- Mac: `brew install poppler`
- Linux: `sudo apt install poppler-utils`

After installing both, restart your terminal/app. Scanned PDFs will then work
automatically — no code changes needed. If OCR tools aren't installed, scanned
PDFs will show a clear error message telling you what's missing, instead of a
generic crash.

**Tip**: OCR accuracy depends heavily on scan quality. For best results, scan
at 300 DPI or higher with good lighting/contrast. If possible, ask for a digital
(non-scanned) version of the resume instead — it'll always extract perfectly.

## Notes
- Max upload size: 5MB.
- Scanned/image-based PDFs won't extract text — only text-based PDFs and DOCX work.
- Uploaded files are deleted immediately after analysis (not stored).
