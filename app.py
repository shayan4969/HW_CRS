import streamlit as st
import tempfile
import pandas as pd
import os
import io
from difflib import SequenceMatcher

st.set_page_config(page_title="HW CRS Evaluator", layout="wide")

st.title("HW CRS Evaluator — Prototype")
st.markdown("""
Upload **Customer binding documents** and your **HW CRS** document.  
The app will extract lines/paragraphs and attempt to match customer requirements to CRS items, then produce a compliance table.
""")

def extract_text_from_file(uploaded_file):
    # Simple text extraction: support .txt, .md, .csv, .docx, .pdf (pdf will try PyMuPDF), .xlsx
    name = uploaded_file.name.lower()
    data = uploaded_file.read()
    text = ""
    if name.endswith(".txt") or name.endswith(".md"):
        try:
            text = data.decode("utf-8")
        except:
            text = data.decode("latin-1")
    elif name.endswith(".csv"):
        try:
            df = pd.read_csv(io.BytesIO(data))
            text = "\n".join(df.astype(str).apply(lambda row: " | ".join(row.values), axis=1).tolist())
        except Exception as e:
            text = ""
    elif name.endswith(".xlsx") or name.endswith(".xls"):
        try:
            df = pd.read_excel(io.BytesIO(data))
            text = "\n".join(df.astype(str).apply(lambda row: " | ".join(row.values), axis=1).tolist())
        except Exception as e:
            text = ""
    elif name.endswith(".docx"):
        try:
            import docx
            from io import BytesIO
            doc = docx.Document(BytesIO(data))
            text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()!=""])
        except Exception as e:
            text = ""
    elif name.endswith(".pdf"):
        try:
            import fitz  # PyMuPDF
            from io import BytesIO
            buf = BytesIO(data)
            doc = fitz.open(stream=buf.read(), filetype="pdf")
            pages = []
            for p in doc:
                pages.append(p.get_text())
            text = "\n".join(pages)
        except Exception as e:
            text = ""
    else:
        # Fallback
        try:
            text = data.decode("utf-8")
        except:
            text = ""
    return text

def split_into_requirements(text):
    # Heuristic splitting: by lines, bullets, or numbered lists.
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            continue
        # treat lines that look like list items as separate
        if s.startswith(("-", "*", "•")) or s[:2].isdigit() and (s[2]=='.' or s[2]==')'):
            lines.append(s)
        else:
            # split long lines by semicolon or " ; " or " — "
            parts = [p.strip() for p in s.replace("—",";").split(";") if p.strip()]
            lines.extend(parts)
    # deduplicate and return
    seen = set()
    out = []
    for l in lines:
        if l not in seen:
            seen.add(l)
            out.append(l)
    return out

def similarity_fuzzy(a,b):
    return SequenceMatcher(None, a, b).ratio()

def compute_matches(customer_reqs, crs_reqs, top_k=1):
    # try to use sentence-transformers embeddings if installed; otherwise use fuzzy.
    use_embeddings = False
    try:
        from sentence_transformers import SentenceTransformer, util
        model = SentenceTransformer('all-MiniLM-L6-v2')
        cust_emb = model.encode(customer_reqs, convert_to_tensor=True)
        crs_emb = model.encode(crs_reqs, convert_to_tensor=True)
        use_embeddings = True
    except Exception:
        use_embeddings = False

    rows = []
    for i, creq in enumerate(customer_reqs):
        best_score = 0.0
        best_j = -1
        best_text = ""
        for j, rreq in enumerate(crs_reqs):
            if use_embeddings:
                import numpy as np
                score = util.cos_sim(cust_emb[i], crs_emb[j]).item()
            else:
                score = similarity_fuzzy(creq.lower(), rreq.lower())
            if score > best_score:
                best_score = score
                best_j = j
                best_text = crs_reqs[j]
        # classify
        if best_score >= 0.8:
            status = "✅ Compliant"
        elif best_score >= 0.5:
            status = "⚠ Partially compliant"
        else:
            status = "❌ Non-compliant / Not found"
        rows.append({
            "Customer Requirement": creq,
            "Matched CRS Requirement": best_text if best_j>=0 else "",
            "Match Score": round(best_score,3),
            "Status": status
        })
    return pd.DataFrame(rows)

st.sidebar.header("Upload files")
cust_file = st.sidebar.file_uploader("Customer binding doc (PDF, DOCX, TXT, CSV, XLSX)", type=["pdf","docx","txt","csv","xlsx","xls"])
crs_file = st.sidebar.file_uploader("HW CRS document (PDF, DOCX, TXT, CSV, XLSX)", type=["pdf","docx","txt","csv","xlsx","xls"])

if st.sidebar.button("Run evaluation"):
    if not cust_file or not crs_file:
        st.sidebar.error("Please upload both files.")
    else:
        with st.spinner("Extracting text..."):
            cust_text = extract_text_from_file(cust_file)
            crs_text = extract_text_from_file(crs_file)
        cust_reqs = split_into_requirements(cust_text)
        crs_reqs = split_into_requirements(crs_text)
        st.subheader("Parsed requirement counts")
        st.write(f"Customer requirements items: {len(cust_reqs)}")
        st.write(f"HW CRS items: {len(crs_reqs)}")
        st.subheader("Top parsed customer requirements (preview)")
        st.write(cust_reqs[:10])
        st.subheader("Top parsed CRS requirements (preview)")
        st.write(crs_reqs[:10])
        with st.spinner("Matching requirements... (fallback: fuzzy matching)"):
            df = compute_matches(cust_reqs, crs_reqs)
        st.subheader("Compliance table")
        st.dataframe(df)
        st.markdown("### Summary")
        total = len(df)
        compliant = (df["Status"]=="✅ Compliant").sum()
        partial = (df["Status"]=="⚠ Partially compliant").sum()
        non = (df["Status"]=="❌ Non-compliant / Not found").sum()
        st.write(f"Compliant: {compliant} / {total}  |  Partially: {partial}  |  Non-compliant: {non}")
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("Download compliance CSV", data=csv, file_name="compliance_report.csv", mime="text/csv")
        st.download_button("Download extracted customer requirements (txt)", data="\n".join(cust_reqs), file_name="customer_reqs.txt")
        st.download_button("Download extracted CRS requirements (txt)", data="\n".join(crs_reqs), file_name="crs_reqs.txt")

st.markdown("----")
st.markdown("**Notes & tips**")
st.markdown("""
- This is a prototype. For production, integrate robust parsing for PDFs and DOCX (OCR for scanned PDFs), more advanced requirement splitting heuristics, and a reliable semantic embedding model (`sentence-transformers`).
- The app will attempt to use `sentence-transformers` if installed; otherwise it falls back to fuzzy matching (difflib).
- To install required packages: `pip install streamlit python-docx PyMuPDF sentence-transformers` (sentence-transformers optional but recommended).
""")
