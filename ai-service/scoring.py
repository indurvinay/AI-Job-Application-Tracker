"""
Real, transparent ATS auditing and resume-to-JD matching functions.
Zero hashing, zero hardcoded scores, zero fake contact fallbacks.
"""

from __future__ import annotations

import io
import math
import re
from collections import Counter
from typing import Dict, List, Optional, Tuple

import pdfplumber

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "has", "have", "in", "is", "it", "its", "of", "on", "or", "our", "that",
    "the", "their", "this", "to", "was", "we", "will", "with", "you", "your",
    "can", "must", "should", "able", "using", "used", "work", "team", "role",
    "job", "year", "years", "experience", "including", "strong", "good",
    "looking", "seeking", "about", "into", "more", "than", "also", "all",
    "any", "not", "who", "what", "when", "where", "which", "while", "within",
}

# Documented ATS scoring rubric (sums to 100)
ATS_WEIGHTS: Dict[str, int] = {
    "email": 15,
    "phone": 10,
    "linkedin": 5,
    "github": 5,
    "heading_experience": 15,
    "heading_education": 10,
    "heading_skills": 15,
    "length_ok": 10,
    "no_tables": 5,
    "no_images": 5,
    "single_column": 5,
}

assert sum(ATS_WEIGHTS.values()) == 100

EMAIL_RE = re.compile(r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b")
# Matches Indian (+91 98765 43210, 98765 43210, 9876543210), US/CA, UK (+44 20 7946 0958),
# and common international phone formats (10 to 15 total digits, bounded against long IDs).
PHONE_RE = re.compile(
    r"(?<!\d)(?:\+\d{1,3}[-.\s]?)?(?:\(\d{2,4}\)[-.\s]?|\d{2,5}[-.\s]?)\d{3,5}[-.\s]?\d{4,5}(?!\d)"
)
LINKEDIN_RE = re.compile(r"linkedin\.com/in/[a-zA-Z0-9_-]+", re.IGNORECASE)
GITHUB_RE = re.compile(r"github\.com/[a-zA-Z0-9_-]+", re.IGNORECASE)

# Word-boundary heading matchers (prevents compound-word false hits like "NOSKILLS")
EXPERIENCE_HEADING_RE = re.compile(
    r"(?im)^\s*(?:work\s+experience|professional\s+experience|experience|employment(?:\s+history)?|work\s+history)\s*:?\s*$"
)
EDUCATION_HEADING_RE = re.compile(
    r"(?im)^\s*(?:education|academic\s+background|academics|qualifications)\s*:?\s*$"
)
SKILLS_HEADING_RE = re.compile(
    r"(?im)^\s*(?:technical\s+skills|core\s+competencies|skills|technologies)\s*:?\s*$"
)
PROJECTS_HEADING_RE = re.compile(r"(?im)^\s*(?:key\s+projects|projects|portfolio)\s*:?\s*$")
SUMMARY_HEADING_RE = re.compile(r"(?im)^\s*(?:professional\s+summary|summary|objective|profile)\s*:?\s*$")


def tokenize(text: str) -> List[str]:
    """
    Tokenize technical resume/JD text:
    - Keeps internal punctuation for tech terms like node.js, c++, c#.
    - Strips leading/trailing punctuation (e.g. 'node.js.' -> 'node.js', 'go.' -> 'go').
    - Preserves standalone uppercase 'R' (the programming language) as 'r',
      while ignoring lowercase 'r' prose typos.
    """
    tokens: List[str] = []
    for raw in re.findall(r"(?<![A-Za-z0-9])[A-Za-z][A-Za-z0-9+#.-]*", text or ""):
        cleaned_case = raw.strip(".,;:!?()-")
        if not cleaned_case:
            continue
        if cleaned_case == "R":
            tokens.append("r")
            continue
        tok = cleaned_case.lower()
        if len(tok) >= 2 and tok not in STOPWORDS:
            tokens.append(tok)
    return tokens


def _detect_multi_column(page) -> bool:
    """
    Detect a genuine vertical column gutter without flagging single-column pages
    that have right-aligned dates/locations:
    1. Group words into 14 pt horizontal bands.
    2. Find horizontal gaps >= 30 pt inside central range [0.25w, 0.75w].
    3. Compute median gutter x-coordinate and count aligned gutter bands
       (>= 6 required).
    4. Require substantial text on BOTH sides of the gutter (>= 15 words each
       across aligned bands) so narrow right-aligned date columns do not trigger.
    5. Require continuous crossing bands (prose bridging across the gutter with
       no >= 30 pt gap) to be <= 35% of aligned gutter bands.
    """
    try:
        words = page.extract_words() or []
        if len(words) < 25 or not page.width:
            return False

        bands: Dict[int, List[dict]] = {}
        for w in words:
            band = int(round(w.get("top", 0) / 14.0))
            bands.setdefault(band, []).append(w)

        lo = page.width * 0.25
        hi = page.width * 0.75
        min_gap = 30.0
        gutter_x_hits: List[Tuple[int, float]] = []

        for band_id, band_words in bands.items():
            if len(band_words) < 2:
                continue
            ordered = sorted(band_words, key=lambda item: item.get("x0", 0))
            for a, b in zip(ordered, ordered[1:]):
                gap_start = a.get("x1", 0)
                gap_end = b.get("x0", 0)
                gap = gap_end - gap_start
                if gap >= min_gap and gap_start <= hi and gap_end >= lo:
                    gutter_x_hits.append((band_id, (gap_start + gap_end) / 2.0))
                    break

        if len(gutter_x_hits) < 6:
            return False

        gxs = sorted(gx for _, gx in gutter_x_hits)
        median_x = gxs[len(gxs) // 2]
        aligned_band_ids = [bid for bid, gx in gutter_x_hits if abs(gx - median_x) <= 35.0]
        if len(aligned_band_ids) < 6:
            return False

        left_words = 0
        right_words = 0
        for bid in aligned_band_ids:
            for w in bands[bid]:
                cx = (w.get("x0", 0) + w.get("x1", 0)) / 2.0
                if cx < median_x:
                    left_words += 1
                else:
                    right_words += 1

        if left_words < 15 or right_words < 15:
            return False

        # Count bands whose prose bridges continuously across median_x
        aligned_set = set(aligned_band_ids)
        crossing_bands = 0
        for bid, band_words in bands.items():
            if bid in aligned_set:
                continue
            ordered = sorted(band_words, key=lambda item: item.get("x0", 0))
            if not ordered:
                continue
            span_start = ordered[0].get("x0", 0)
            span_end = ordered[-1].get("x1", 0)
            if span_start < median_x - 20 and span_end > median_x + 20:
                crossing_bands += 1

        if crossing_bands > 0.35 * len(aligned_band_ids):
            return False

        return True
    except Exception:
        return False


def inspect_pdf_and_extract(pdf_bytes: bytes) -> dict:
    """Extract text and structural layout signals purely in memory."""
    text_parts: List[str] = []
    page_count = 0
    table_count = 0
    image_count = 0
    multi_column_pages: List[int] = []
    parse_error: Optional[str] = None

    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            page_count = len(pdf.pages)
            for idx, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text() or ""
                if page_text:
                    text_parts.append(page_text)
                try:
                    tables = page.extract_tables() or []
                    table_count += len(tables)
                except Exception:
                    pass
                try:
                    image_count += len(page.images or [])
                except Exception:
                    pass
                if _detect_multi_column(page):
                    multi_column_pages.append(idx)
    except Exception as exc:
        parse_error = str(exc)

    return {
        "text": "\n".join(text_parts).strip(),
        "page_count": page_count,
        "table_count": table_count,
        "image_count": image_count,
        "multi_column_pages": multi_column_pages,
        "parse_error": parse_error,
    }


def evaluate_ats_resume(
    text: str,
    *,
    page_count: int = 1,
    table_count: int = 0,
    image_count: int = 0,
    multi_column_pages: Optional[List[int]] = None,
    parse_error: Optional[str] = None,
) -> dict:
    """Compute a documented, weighted ATS score (0-100) strictly from checks."""
    multi_column_pages = multi_column_pages or []
    cleaned = (text or "").strip()

    if parse_error or not cleaned:
        return {
            "parseability_score": 0,
            "score_method": "weighted_rule_checks_v1",
            "score_weights": ATS_WEIGHTS,
            "score_breakdown": {k: 0 for k in ATS_WEIGHTS},
            "contact_info": {"email": None, "phone": None, "linkedin": None, "github": None},
            "word_count": 0,
            "page_count": page_count,
            "table_count": table_count,
            "image_count": image_count,
            "multi_column_pages": multi_column_pages,
            "passed_checks": [],
            "warnings": [
                {
                    "code": "SCANNED_OR_UNREADABLE",
                    "severity": "High",
                    "text": (
                        f"Could not parse PDF ({parse_error})."
                        if parse_error
                        else "No selectable text layer found. The PDF appears scanned or image-only."
                    ),
                }
            ],
        }

    words = cleaned.split()
    word_count = len(words)

    email_m = EMAIL_RE.search(cleaned)
    phone_m = PHONE_RE.search(cleaned)
    linkedin_m = LINKEDIN_RE.search(cleaned)
    github_m = GITHUB_RE.search(cleaned)

    has_exp = bool(EXPERIENCE_HEADING_RE.search(cleaned))
    has_edu = bool(EDUCATION_HEADING_RE.search(cleaned))
    has_skills = bool(SKILLS_HEADING_RE.search(cleaned))
    has_projects = bool(PROJECTS_HEADING_RE.search(cleaned))
    has_summary = bool(SUMMARY_HEADING_RE.search(cleaned))

    length_ok = (200 <= word_count <= 1200) and (1 <= page_count <= 2)
    no_tables = table_count == 0
    no_images = image_count == 0
    single_column = len(multi_column_pages) == 0

    checks = {
        "email": bool(email_m),
        "phone": bool(phone_m),
        "linkedin": bool(linkedin_m),
        "github": bool(github_m),
        "heading_experience": has_exp,
        "heading_education": has_edu,
        "heading_skills": has_skills,
        "length_ok": length_ok,
        "no_tables": no_tables,
        "no_images": no_images,
        "single_column": single_column,
    }

    score_breakdown = {k: (ATS_WEIGHTS[k] if passed else 0) for k, passed in checks.items()}
    total_score = sum(score_breakdown.values())

    passed_checks: List[str] = []
    warnings: List[dict] = []

    if email_m:
        passed_checks.append(f"Email detected ({email_m.group(0)})")
    else:
        warnings.append({"code": "MISSING_EMAIL", "severity": "High", "text": "Missing email address."})

    if phone_m:
        passed_checks.append("Phone number detected")
    else:
        warnings.append({"code": "MISSING_PHONE", "severity": "Medium", "text": "Missing phone number."})

    if linkedin_m:
        passed_checks.append("LinkedIn profile URL detected")
    else:
        warnings.append({"code": "MISSING_LINKEDIN", "severity": "Low", "text": "No LinkedIn profile URL found."})

    if github_m:
        passed_checks.append("GitHub profile URL detected")
    else:
        warnings.append({"code": "MISSING_GITHUB", "severity": "Low", "text": "No GitHub profile URL found."})

    if has_exp:
        passed_checks.append("Standard Experience heading found")
    else:
        warnings.append({"code": "MISSING_EXPERIENCE", "severity": "High", "text": "Missing standard Experience heading line."})

    if has_edu:
        passed_checks.append("Standard Education heading found")
    else:
        warnings.append({"code": "MISSING_EDUCATION", "severity": "Medium", "text": "Missing standard Education heading line."})

    if has_skills:
        passed_checks.append("Standard Skills heading found")
    else:
        warnings.append({"code": "MISSING_SKILLS", "severity": "High", "text": "Missing standard Skills heading line."})

    if has_projects:
        passed_checks.append("Optional Projects heading found")
    if has_summary:
        passed_checks.append("Optional Summary heading found")

    if word_count < 200:
        warnings.append({
            "code": "LOW_WORD_COUNT",
            "severity": "High",
            "text": f"Low word count ({word_count} words). Aim for 200–1200 words.",
        })
    elif word_count > 1200:
        warnings.append({
            "code": "HIGH_WORD_COUNT",
            "severity": "Medium",
            "text": f"High word count ({word_count} words). Keep concise (200–1200 words).",
        })

    if page_count > 2:
        warnings.append({
            "code": "TOO_LONG",
            "severity": "Medium",
            "text": f"Resume spans {page_count} pages. Keep to 1–2 pages.",
        })

    if length_ok:
        passed_checks.append(f"Length in target range ({word_count} words, {page_count} page(s))")

    if no_tables:
        passed_checks.append("No embedded tables detected")
    else:
        warnings.append({
            "code": "TABLE_DETECTED",
            "severity": "High",
            "text": f"Detected {table_count} table(s). Some ATS parsers scramble table cells.",
        })

    if no_images:
        passed_checks.append("No embedded images detected")
    else:
        warnings.append({
            "code": "IMAGE_DETECTED",
            "severity": "Medium",
            "text": f"Detected {image_count} embedded image(s). Text inside graphics is ignored by ATS.",
        })

    if single_column:
        passed_checks.append("Single-column text flow verified")
    else:
        warnings.append({
            "code": "MULTI_COLUMN_DETECTED",
            "severity": "High",
            "text": f"Possible multi-column layout on page(s): {', '.join(map(str, multi_column_pages))}.",
        })

    return {
        "parseability_score": total_score,
        "score_method": "weighted_rule_checks_v1",
        "score_weights": ATS_WEIGHTS,
        "score_breakdown": score_breakdown,
        "contact_info": {
            "email": email_m.group(0) if email_m else None,
            "phone": phone_m.group(0) if phone_m else None,
            "linkedin": linkedin_m.group(0) if linkedin_m else None,
            "github": github_m.group(0) if github_m else None,
        },
        "word_count": word_count,
        "page_count": page_count,
        "table_count": table_count,
        "image_count": image_count,
        "multi_column_pages": multi_column_pages,
        "passed_checks": passed_checks,
        "warnings": warnings,
    }


def compute_keyword_overlap(resume_text: str, jd_text: str) -> Tuple[float, List[str], List[str]]:
    """Return (score_0_100, matched_keywords, missing_keywords)."""
    resume_tokens = set(tokenize(resume_text))
    jd_tokens = set(tokenize(jd_text))
    if not jd_tokens:
        return 0.0, [], []
    matched = sorted(jd_tokens & resume_tokens)
    missing = sorted(jd_tokens - resume_tokens)
    score = round(100.0 * len(matched) / len(jd_tokens), 2)
    return score, matched, missing


def compute_tfidf_cosine(resume_text: str, jd_text: str) -> float:
    """Pure-Python TF-IDF cosine similarity over the 2-document pair (0–100)."""
    r_tokens = tokenize(resume_text)
    j_tokens = tokenize(jd_text)
    if not r_tokens or not j_tokens:
        return 0.0

    docs = [r_tokens, j_tokens]
    vocab = sorted(set(r_tokens) | set(j_tokens))
    df: Dict[str, int] = {t: sum(1 for d in docs if t in d) for t in vocab}

    def tfidf_vec(tokens: List[str]) -> Dict[str, float]:
        counts = Counter(tokens)
        total = float(len(tokens))
        return {
            t: (counts[t] / total) * (math.log((1.0 + len(docs)) / (1.0 + df[t])) + 1.0)
            for t in counts
        }

    v1 = tfidf_vec(r_tokens)
    v2 = tfidf_vec(j_tokens)
    common = set(v1) & set(v2)
    dot = sum(v1[t] * v2[t] for t in common)
    n1 = math.sqrt(sum(val * val for val in v1.values()))
    n2 = math.sqrt(sum(val * val for val in v2.values()))
    if n1 == 0.0 or n2 == 0.0:
        return 0.0
    return round(100.0 * (dot / (n1 * n2)), 2)


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    na = math.sqrt(sum(a * a for a in vec_a))
    nb = math.sqrt(sum(b * b for b in vec_b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (na * nb)))


def compute_hybrid_match(
    keyword_score: float,
    tfidf_score: float,
    embedding_score: Optional[float] = None,
    llm_rubric_score: Optional[float] = None,
) -> dict:
    """
    Combine only AVAILABLE signals using documented base weights, renormalized
    to 100% over available components.
    """
    base_weights = {
        "keyword_overlap": 0.25,
        "tfidf_cosine": 0.25,
        "embedding_cosine": 0.25,
        "llm_rubric": 0.25,
    }
    available: Dict[str, float] = {
        "keyword_overlap": keyword_score,
        "tfidf_cosine": tfidf_score,
    }
    if embedding_score is not None:
        available["embedding_cosine"] = embedding_score
    if llm_rubric_score is not None:
        available["llm_rubric"] = llm_rubric_score

    weight_sum = sum(base_weights[k] for k in available)
    normalized_weights = {k: round(base_weights[k] / weight_sum, 4) for k in available}
    hybrid = round(sum(available[k] * (base_weights[k] / weight_sum) for k in available), 2)

    return {
        "match_score": round(hybrid),
        "hybrid_score": hybrid,
        "method": "hybrid_weighted_v1",
        "weights_used": normalized_weights,
        "methods": {
            "keyword_overlap": {"score": keyword_score, "available": True},
            "tfidf_cosine": {"score": tfidf_score, "available": True},
            "embedding_cosine": {
                "score": embedding_score,
                "available": embedding_score is not None,
            },
            "llm_rubric": {
                "score": llm_rubric_score,
                "available": llm_rubric_score is not None,
            },
        },
    }


def delimit_untrusted_text(label: str, text: str) -> str:
    """Wrap untrusted user/document content inside XML-style delimiters to resist prompt injection."""
    safe_tag = re.sub(r"[^A-Z0-9_]", "_", label.upper())
    sanitized = (text or "").replace(f"</{safe_tag}>", f"[/{safe_tag}]")
    return f"<{safe_tag}>\n{sanitized.strip()}\n</{safe_tag}>"
