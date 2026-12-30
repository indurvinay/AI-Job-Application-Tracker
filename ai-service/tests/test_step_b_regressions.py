"""
Regression tests for Stage-1->Stage-2 Step B fixes (written to fail before fixes).
Uses brand-new synthetic PDFs (does NOT import or depend on benchmark_v2.py).
"""

from __future__ import annotations

import io
import os
import sys
import unittest
from pathlib import Path

AI_SERVICE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AI_SERVICE_DIR))

from fastapi.testclient import TestClient  # noqa: E402
import main as ai_main  # noqa: E402
from scoring import PHONE_RE, inspect_pdf_and_extract, tokenize  # noqa: E402


def _make_positioned_pdf(items: list[tuple[float, float, str]]) -> bytes:
    """Create a valid single-page PDF with explicit (x, y, text) placements."""
    parts = ["BT", "/F1 9 Tf"]
    for x, y, text in items:
        esc = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        parts.append(f"1 0 0 1 {x:.1f} {y:.1f} Tm ({esc}) Tj")
    parts.append("ET")
    stream = "\n".join(parts).encode("latin-1", errors="replace")

    objs = [
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 1 0 R >> >> /Contents 4 0 R >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"\nendstream",
        b"<< /Type /Catalog /Pages 2 0 R >>",
    ]
    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objs, 1):
        offsets.append(buf.tell())
        buf.write(f"{i} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.write(
        f"trailer\n<< /Size {len(objs) + 1} /Root 5 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii")
    )
    return buf.getvalue()


class TestStepBRegressions(unittest.TestCase):
    def test_1_embed_model_is_gemini_embedding_2(self):
        self.assertEqual(ai_main.GEMINI_EMBED_MODEL, "gemini-embedding-2")

    def test_2_phone_regex_supports_indian_and_international(self):
        samples = [
            "+91 98765 43210",
            "+91-9876543210",
            "+91 9876543210",
            "98765 43210",
            "9876543210",
            "+1-555-010-2040",
            "(555) 123-4567",
            "+44 20 7946 0958",
        ]
        for s in samples:
            self.assertIsNotNone(PHONE_RE.search(f"Contact: {s}"), f"PHONE_RE missed: {s!r}")

    def test_3_tokenize_strips_trailing_punctuation_keeps_tech_and_R(self):
        tokens = tokenize("Built APIs with node.js., go., c++,, c#., and R, plus SQL.")
        self.assertIn("node.js", tokens)
        self.assertNotIn("node.js.", tokens)
        self.assertIn("go", tokens)
        self.assertNotIn("go.", tokens)
        self.assertIn("c++", tokens)
        self.assertIn("c#", tokens)
        self.assertIn("r", tokens)
        # lowercase single-letter 'r' in typo prose must not match as R language
        self.assertNotIn("r", tokenize("they r going to ship quickly"))

    def test_4a_single_column_with_right_aligned_dates_not_flagged(self):
        items = [
            (48, 748, "PRIYA NAIR"),
            (48, 732, "EXPERIENCE"),
        ]
        # 8 experience headers with right-aligned dates + full-width bullets below each
        y = 710
        for idx in range(7):
            items.append((48, y, f"Software Engineer Role {idx} at Example Corp"))
            items.append((470, y, f"Jan 202{idx % 6} - Dec 202{idx % 6}"))
            y -= 15
            items.append(
                (48, y, "Designed scalable backend APIs and improved database query throughput across multiple cloud services.")
            )
            y -= 15
            items.append(
                (48, y, "Collaborated closely with frontend engineers to deliver reliable customer analytics dashboards on time.")
            )
            y -= 18

        pdf = _make_positioned_pdf(items)
        info = inspect_pdf_and_extract(pdf)
        self.assertEqual(info["multi_column_pages"], [], f"False multi-column on right-aligned dates: {info}")

    def test_4b_true_two_column_resume_is_detected(self):
        items = [
            (48, 750, "SAMIR PATEL - FULL STACK ENGINEER"),
        ]
        left_lines = [
            "SKILLS",
            "Python FastAPI SQL",
            "React Node Express",
            "Docker Linux Git",
            "EDUCATION",
            "B.Tech Computer Sci",
            "State Tech Institute",
            "CGPA 8.7 / 10.0",
            "LANGUAGES",
            "English Hindi Telugu",
        ]
        right_lines = [
            "EXPERIENCE",
            "Built microservice REST APIs serving clients daily",
            "Implemented automated CI pipelines and unit tests",
            "Improved query indexing latency on Postgres tables",
            "Delivered React Kanban workflow tracker components",
            "Configured rate limits and strict JWT verification",
            "Reviewed pull requests across backend engineering",
            "Documented deployment guides and API contracts",
            "Supported incident triage and latency monitoring",
            "Collaborated with product teams on sprint planning",
        ]
        y = 710
        for ll, rl in zip(left_lines, right_lines):
            items.append((48, y, ll))
            items.append((255, y, rl))
            y -= 20

        pdf = _make_positioned_pdf(items)
        info = inspect_pdf_and_extract(pdf)
        self.assertIn(1, info["multi_column_pages"], "True two-column resume was missed!")

    def test_5_fastapi_enforces_x_service_key(self):
        os.environ["SERVICE_API_KEY"] = "test-shared-secret-key"
        import importlib

        importlib.reload(ai_main)
        client = TestClient(ai_main.app)
        sample_pdf = _make_positioned_pdf([(48, 740, "hello")])

        r_no_key = client.post("/ats-check", files={"resume": ("a.pdf", sample_pdf, "application/pdf")})
        self.assertEqual(r_no_key.status_code, 401, f"Expected 401 without X-Service-Key, got {r_no_key.status_code}")

        r_bad_key = client.post(
            "/ats-check",
            headers={"X-Service-Key": "wrong-key"},
            files={"resume": ("a.pdf", sample_pdf, "application/pdf")},
        )
        self.assertEqual(r_bad_key.status_code, 401)

        r_ok = client.post(
            "/ats-check",
            headers={"X-Service-Key": "test-shared-secret-key"},
            files={"resume": ("a.pdf", sample_pdf, "application/pdf")},
        )
        self.assertEqual(r_ok.status_code, 200)


if __name__ == "__main__":
    unittest.main()
