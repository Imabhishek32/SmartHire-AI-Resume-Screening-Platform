"""Resume parsing and transparent, rule-based matching."""
import io, re
import fitz
from docx import Document

def extract_text(name, data):
    if name.lower().endswith(".pdf") and data.startswith(b"%PDF"):
        with fitz.open(stream=data, filetype="pdf") as pdf:
            text = "\n".join(p.get_text() for p in pdf)
    elif name.lower().endswith(".docx") and data.startswith(b"PK"):
        doc = Document(io.BytesIO(data))
        cells = [c.text for t in doc.tables for r in t.rows for c in r.cells]
        text = "\n".join([p.text for p in doc.paragraphs] + cells)
    else:
        raise ValueError("Only real PDF or DOCX files are accepted.")
    if not text.strip():
        raise ValueError("No text found. Scanned resumes are not supported.")
    return text.replace("\x00", "")

def contact(text):
    email = re.search(r"[\w.+-]+@[\w-]+(\.[\w-]+)+", text)
    phone = re.search(r"\+?\d[\d ()-]{8,15}\d", text)
    first = text.strip().splitlines()[0].strip()
    name = first if re.fullmatch(r"[^\W\d_][^\d@|:,]{1,60}", first) else "Not specified"
    return {"name": name, "email": email[0] if email else "", "phone": phone[0] if phone else ""}

def evidence(skill, text):
    pattern = rf"(?<![\w+#]){re.escape(skill)}(?![\w+#])"
    return next((line.strip()[:160] for line in text.splitlines() if re.search(pattern, line, re.I)), "")

def split(skills):
    return [s.strip() for s in skills.split(",") if s.strip()]

def match(job, text):
    def coverage(skills):
        found = {s: e for s in skills if (e := evidence(s, text))}
        return (len(found) / len(skills) if skills else 1), found, [s for s in skills if s not in found]

    required, optional = split(job.required_skills), split(job.optional_skills)
    req, req_found, missing = coverage(required)
    opt, opt_found, _ = coverage(optional)
    years = max((float(y) for y in re.findall(r"(\d{1,2}(?:\.\d)?)\+?\s*(?:years?|yrs?)", text, re.I)), default=0)
    exp = min(years / job.min_experience, 1) if job.min_experience else 1
    levels = {4: r"ph\.?d|doctorate", 3: r"master|m\.?tech|\bmca\b|\bmba\b|m\.sc", 2: r"bachelor|b\.?tech|\bbca\b|b\.sc|\bb\.e\b", 1: r"diploma"}
    level = next((n for n, p in levels.items() if re.search(p, text, re.I)), 0)
    edu = 1 if level >= job.education else 0
    section = re.search(r"^\s*(?:academic |personal )?projects?\b.*?(?=^\s*(?:education|experience|skills|certifications)\b|\Z)", text, re.I | re.M | re.S)
    used = [s for s in required if section and evidence(s, section[0])]
    proj = len(used) / len(required) if required else 1
    parts = [("Required skills", req, 40), ("Experience", exp, 25), ("Projects", proj, 15), ("Education", edu, 10), ("Optional skills", opt, 10)]
    rows = [{"label": n, "points": round(r * w, 1), "max": w} for n, r, w in parts]
    return round(sum(r["points"] for r in rows), 1), {"parts": rows, "found": {**req_found, **opt_found}, "unverified": missing, "years": years}
