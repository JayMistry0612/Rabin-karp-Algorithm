import streamlit as st
import os
import re
from collections import defaultdict
import PyPDF2
import docx
import tempfile

def get_extension(path):
    return os.path.splitext(path)[1].lower()

def read_text_file(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def read_pdf(path):
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text

def read_docx(path):
    d = docx.Document(path)
    return "\n".join(p.text for p in d.paragraphs)

def load_file_as_text(path):
    ext = get_extension(path)
    if ext in {
        ".txt", ".py", ".java", ".c", ".cpp", ".js", ".ts",
        ".html", ".css", ".php", ".go", ".rs",
        ".json", ".xml", ".csv"
    }:
        return read_text_file(path)
    elif ext == ".pdf":
        return read_pdf(path)
    elif ext == ".docx":
        return read_docx(path)
    else:
        raise ValueError("Unsupported file type")

def normalize_text(text):
    text = text.lower()
    text = re.sub(r"//.*", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"#.*", "", text)
    text = re.sub(r"\s+", "", text)
    return text

def rolling_hash(s, base=256, mod=10**9 + 7):
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % mod
    return h

def build_hash_map(text, k):
    m = defaultdict(list)
    for i in range(len(text) - k + 1):
        h = rolling_hash(text[i:i+k])
        m[h].append(i)
    return m

def verify_matches(textA, textB, mapA, mapB, k):
    matches = []
    for h in mapA:
        if h in mapB:
            for i in mapA[h]:
                for j in mapB[h]:
                    if textA[i:i+k] == textB[j:j+k]:
                        matches.append((i, j))
    return matches

def similarity_score(textA, textB, matches, k):
    if not matches:
        return 0
    unique_A = {i for i, _ in matches}
    unique_B = {j for _, j in matches}
    total_A = len(textA) - k + 1
    total_B = len(textB) - k + 1
    return min(
        len(unique_A) / total_A if total_A > 0 else 0,
        len(unique_B) / total_B if total_B > 0 else 0
    )

def similarity_label(percent):
    if percent < 15:
        return "Not Similar"
    elif percent < 40:
        return "Partially Similar"
    elif percent < 80:
        return "Highly Similar"
    else:
        return "Exact Same"

def save_uploaded_file(uploaded_file):
    suffix = os.path.splitext(uploaded_file.name)[1]
    temp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    temp.write(uploaded_file.read())
    temp.close()
    return temp.name

def rabin_karp_file_similarity(fileA, fileB, k):
    textA = normalize_text(load_file_as_text(fileA))
    textB = normalize_text(load_file_as_text(fileB))
    mapA = build_hash_map(textA, k)
    mapB = build_hash_map(textB, k)
    matches = verify_matches(textA, textB, mapA, mapB, k)
    score = similarity_score(textA, textB, matches, k)
    percent = round(score * 100, 2)
    return percent, similarity_label(percent), len(matches)

st.set_page_config(page_title="File Similarity Checker", layout="centered")
st.title("📁 Rabin–Karp File Similarity Checker")

file1 = st.file_uploader("Upload File 1")
file2 = st.file_uploader("Upload File 2")
k = st.slider("k-gram length", 10, 100, 50)

if st.button("Check Similarity"):
    if file1 and file2:
        try:
            path1 = save_uploaded_file(file1)
            path2 = save_uploaded_file(file2)

            percent, label, matches = rabin_karp_file_similarity(path1, path2, k)

            st.metric("Similarity (%)", percent)
            st.metric("Verified Matches", matches)

            if label == "Not Similar":
                st.success(label)
            elif label == "Partially Similar":
                st.info(label)
            elif label == "Highly Similar":
                st.warning(label)
            else:
                st.error(label)

        except Exception as e:
            st.error(str(e))
    else:
        st.warning("Please upload both files")