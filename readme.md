# Rabin–Karp File Similarity Checker

A small Streamlit app that compares two files using a k-gram Rabin–Karp rolling-hash approach. The app normalizes inputs (lowercases, strips common comment styles and whitespace) and reports a similarity percentage, verified match count, and a qualitative label.

**Features**
- Compares text and source code files, plus PDF and DOCX.
- Configurable `k`-gram length via a slider (10–100).
- Removes common comment styles (`//`, `/* */`, `#`) and whitespace before comparing.
- Uses a rolling hash + verification step to reduce false positives.

**Supported file types**
- .txt, .py, .java, .c, .cpp, .js, .ts, .html, .css, .php, .go, .rs
- .json, .xml, .csv
- .pdf (requires `PyPDF2`), .docx (requires `python-docx`)

**Requirements**
- Python 3.8+
- pip packages: `streamlit`, `PyPDF2`, `python-docx`

Install dependencies:

```bash
pip install -r requirements.txt
# or
pip install streamlit PyPDF2 python-docx
```

**Run**

From the project folder run:

```bash
streamlit run app.py
```

Then use the web UI to upload two files, adjust the `k-gram length` slider (default 50), and click "Check Similarity".

**Output explained**
- `Similarity (%)`: estimated overlap percentage based on matched k-grams.
- `Verified Matches`: number of verified matching k-gram positions.
- Qualitative label:
  - `< 15%` — Not Similar
  - `15%–39.99%` — Partially Similar
  - `40%–79.99%` — Highly Similar
  - `>= 80%` — Exact Same

**Notes & limitations**
- Normalization removes comments and all whitespace; this may alter context for some comparisons (especially prose vs code).
- Very large files or very small `k` values can increase memory and runtime usage.
- PDF/DOCX extraction quality depends on document structure; results may vary.
- Uploaded files are written to temporary files on disk and not automatically deleted by the app.

**License**
Choose and add your preferred license.

**Files**
- `app.py` — main Streamlit app and Rabin–Karp implementation
- `requirements.txt` — Python dependencies


