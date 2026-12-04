# Resume and Job Description Matcher

A small local NLP project for comparing resume text with a job description. It calculates TF-IDF cosine similarity, detects skills from an editable vocabulary, shows skills appearing in both documents, flags job skills not found in the resume text, and gives sentence-level evidence for detected matches.

## Run on Windows

1. Install Python 3.10 or newer.
2. Open PowerShell in this folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the dependencies and start the app:

   ```powershell
   python -m pip install -r requirements.txt
   streamlit run app.py
   ```

5. Streamlit opens the app in your browser. Upload a PDF, DOCX, or TXT resume, or paste resume text, then paste the target job description and select **Analyze match**.

## Run on macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## How the analysis works

- `TfidfVectorizer` converts both texts into weighted word and phrase features.
- Cosine similarity measures overlap between those text vectors.
- A built-in, editable skills vocabulary scans for technical and workplace terms.
- The displayed content score combines text similarity (65%) and detected job-skill coverage (35%) when skills are found. If no listed job skills are detected, it uses text similarity alone.
- Matched skills include a short sentence from the resume as evidence. Potential gaps are words found in the job description but not in the resume text.

This is an explainable baseline NLP matcher, not a semantic language model. It may miss synonyms and skills outside its vocabulary. The score is not a hiring probability and should not replace human review. Only include skills in your resume that you can support with real experience.

## Privacy and file support

The app is designed for local use. It does not send resume text to an external API or save uploaded files to disk. PDF, DOCX, and TXT files are supported. Scanned PDFs need OCR before they contain extractable text. Avoid exposing the app to a public network when working with personal documents.

## Customize

Edit `SKILLS` in `matcher.py` to add terms relevant to a role, and adjust the score weights in `analyze_texts` if you want to experiment. The skill checker uses phrase matching, so include common acronyms and variants as separate entries where appropriate.

## Project structure

```text
AI_Resume_Job_Matcher/
├── app.py            # Streamlit interface
├── matcher.py        # Text extraction, TF-IDF matching, and skill analysis
├── requirements.txt  # Python packages
├── run_windows.bat   # Windows launcher
├── .gitignore
└── README.md
```
