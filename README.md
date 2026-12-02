# 📄 Agentic AI Resume Analyzer & Job Matching System

A Streamlit web app that uses three AI agents, coordinated with **LangGraph** and powered by **Google Gemini**, to compare a resume with a job description.

1. **Resume Analyzer Agent** – extracts name, education, skills, projects, experience and certifications from the resume.
2. **Job Matching Agent** – finds matched, related and missing skills and calculates a match percentage.
3. **Skill Gap Analyzer Agent** – explains why each missing skill matters and suggests topics and practical tasks.

Execution order (LangGraph): `START → resume_analyzer → job_matcher → skill_gap_analyzer → END`

The final results are shown in the app and can be downloaded as a PDF report.

---

## Project structure and file responsibilities

```
Agentic_AI_Resume_Analyzer/
├── app.py                  # Streamlit UI: uploads, progress, results, PDF download
├── agents.py               # Gemini setup + the 3 agents (prompts unchanged from the notebook)
├── graph_workflow.py       # LangGraph state, nodes, edges and run_workflow()
├── resume_parser.py        # PDF text extraction + validation (invalid / empty / scanned / protected PDFs)
├── report_generator.py     # Builds the final PDF report (reportlab) and returns it as bytes
├── models.py               # Pydantic schemas (ResumeProfile, JobMatchResult, SkillGapResult, ...)
├── requirements.txt        # Python dependencies
├── .env.example            # Template for your local API key (copy to .env)
├── .gitignore              # Keeps .env and secrets out of GitHub
├── README.md
├── .streamlit/
│   ├── config.toml         # Streamlit settings (upload limit, theme)
│   └── secrets.toml.example# Template for Streamlit secrets
└── utils/
    ├── __init__.py
    └── helper_functions.py # API key / model settings loading + small display helpers
```

| File | What it does | Notebook steps it came from |
|---|---|---|
| `models.py` | All Pydantic output schemas, unchanged | 5.1, 8.1, 9.1 |
| `agents.py` | Gemini LLM + embeddings setup, the three agent functions | 3, 7, 8, 9 |
| `graph_workflow.py` | `JobAssistantState`, 3 nodes, edges, compile, run | 10.2 – 10.6 |
| `resume_parser.py` | `extract_text_from_pdf()` | 6.3, 8.5 |
| `report_generator.py` | `generate_pdf_report()` | 11.5 |
| `app.py` | Streamlit interface (replaces the `print` report) | 10.7, 11.1 – 11.4 |
| `utils/helper_functions.py` | Replaces `userdata.get('genai')` | 2 |

### What changed from the notebook (and why)

| Notebook (Colab) | Streamlit project |
|---|---|
| `google.colab.userdata.get('genai')` | `.env` file / environment variable locally, Streamlit secrets when deployed |
| Hardcoded `/content/...pdf` paths | PDF uploads in the browser |
| `files.download(...)` | `st.download_button` |
| PDF saved to disk | PDF built in memory and downloaded |
| `!pip install ...` | `requirements.txt` |
| Model created once at import | Model created on first use (so the key is read safely at run time) |

**Unchanged:** all three prompts, all Pydantic schemas, the LangGraph state, nodes and edges, the model names (`gemini-3.6-flash`, `gemini-embedding-001`) and `temperature=0`.

**Left out of `requirements.txt` on purpose:** `faiss-cpu`, `langchain-community`, `langchain-text-splitters` and the `langchain` meta-package. Your notebook installed them, but no code in the notebook imports or uses them. The embeddings object from Step 3 is kept in `agents.py` (`get_embeddings()`), but none of the three agents use it, so the workflow never calls it. If you add a feature that needs FAISS later, add `faiss-cpu` to `requirements.txt`.

---

## Run locally in VS Code

### 1. Open the folder
`File → Open Folder…` and choose `Agentic_AI_Resume_Analyzer`. Open the terminal with `` Ctrl+` ``.

### 2. Create and activate a virtual environment

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then try again.

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

In VS Code press `Ctrl+Shift+P` → **Python: Select Interpreter** → choose the `.venv` one.

### 3. Install the dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your API key
Copy `.env.example` to `.env` and put your key in it.

Windows: `copy .env.example .env`  |  macOS/Linux: `cp .env.example .env`

```
GOOGLE_API_KEY=your_real_key_here
```
This is the same key you stored as the `genai` secret in Colab. The `.env` file is listed in `.gitignore`, so it will not be uploaded to GitHub.

### 5. Start the app
```bash
streamlit run app.py
```
Your browser opens at `http://localhost:8501`. Upload a resume PDF and a job description PDF, then click **Analyze Resume**.

> Always start the app from inside the project folder so imports like `from utils.helper_functions import ...` resolve.

---

## Deploy on Streamlit Community Cloud

### 1. Upload the project to GitHub
Check first that `.env` is **not** in the folder you upload (it is ignored by `.gitignore`).

```bash
git init
git add .
git status          # make sure .env and .streamlit/secrets.toml are NOT listed
git commit -m "Agentic AI Resume Analyzer - Streamlit app"
git branch -M main
git remote add origin https://github.com/<your-username>/Agentic_AI_Resume_Analyzer.git
git push -u origin main
```
Create the empty repository on github.com first (**New repository**, no README/.gitignore). Keep the project files at the **root** of the repository, with `app.py` and `requirements.txt` at the top level.

### 2. Create the app
1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** and pick your repository and the `main` branch.
3. Set **Main file path** to `app.py`.
4. Open **Advanced settings** and choose a Python version (3.11 or 3.12 are safe choices).

### 3. Add your secret (never put the key in code)
In **Advanced settings → Secrets**, paste:
```toml
GOOGLE_API_KEY = "your_real_key_here"
```
After deployment you can edit this under **App settings → Secrets**. Then click **Deploy**.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Sidebar shows "API key missing" | Create `.env` (local) or add the secret (Streamlit Cloud), then restart the app |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt`; start Streamlit from the project folder |
| "No readable text was found" | The PDF is a scanned image. Upload a text-based PDF (you can select the text). OCR is not included |
| Model error / "model not found" | Set `GEMINI_MODEL` in `.env` to a model available for your key (the default is the one from your notebook) |
| `with_structured_output` / `json_schema` error | Upgrade: `pip install -U langchain-google-genai langchain-core` |
| Quota / rate-limit errors | Wait a minute and retry, or check your Google AI Studio quota |
| `$` or special characters look odd in the PDF | The PDF uses a built-in font; characters outside Western European text (e.g. emoji) are replaced with `?` |

## Notes

* Uploaded files are processed in memory and are not saved by the app. The text of the resume and job description is sent to the Gemini API.
* Match scores come from an LLM following the notebook's prompt, so treat them as guidance, not an exact measurement.
* To lock the exact versions that worked in Colab, run `!pip freeze | grep -i -E "streamlit|langchain|langgraph|pydantic|pypdf|reportlab"` in your notebook and copy those versions into `requirements.txt`.
