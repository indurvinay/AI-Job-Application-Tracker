"""
Generate 36 draft synthetic E2 resume-JD pairs (6 domains x 6 fit levels)
and blind, shuffled blank CSV rating sheets for 3 independent raters.

IMPORTANT:
- Does NOT run any scoring function, ATS check, or Gemini API call.
- Keeps intended_fit ONLY in evaluation/e2_intended_fit_key.json (hidden from raters).
- Per protocol rule #4, an independent person who has NOT seen ai-service/scoring.py
  should review/edit evaluation/e2_pairs.json before running Stage 3.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVAL_DIR = Path(__file__).resolve().parent
SHEETS_DIR = ROOT / "paper_evidence" / "sheets"
SEED = 20261230

JOB_DESCRIPTIONS = {
    "frontend": {
        "title": "Frontend Software Engineer",
        "company_style": "B2B SaaS Analytics Company",
        "jd": (
            "We are hiring a Frontend Software Engineer to build accessible customer dashboards and interactive workflow tools. "
            "Responsibilities: develop reusable React and TypeScript UI components, manage asynchronous state with REST APIs, "
            "optimize bundle size and Core Web Vitals, collaborate with product designers on responsive Tailwind CSS layouts, "
            "and write automated component tests using Vitest or React Testing Library. "
            "Required: 2+ years with React, modern JavaScript/TypeScript, HTML/CSS, Git workflows, and API integration. "
            "Preferred: Recharts or D3 data visualization, Vite, and Playwright end-to-end testing."
        ),
    },
    "backend_python": {
        "title": "Backend Engineer (Python / APIs)",
        "company_style": "Fintech Payments Platform",
        "jd": (
            "Join our core API team building reliable payment reconciliation and webhook services. "
            "Responsibilities: design REST endpoints with FastAPI and Pydantic validation, maintain PostgreSQL schemas and indexes, "
            "implement JWT authentication and rate limiting, integrate third-party message queues, and monitor p95 latency. "
            "Required: strong Python 3, SQL/PostgreSQL query tuning, Docker containerization, automated pytest coverage, and Linux basics. "
            "Preferred: Redis caching, SQLAlchemy or Prisma, and cloud deployment on AWS or Render."
        ),
    },
    "data_ml": {
        "title": "Junior Machine Learning Engineer",
        "company_style": "E-Commerce Search Team",
        "jd": (
            "We are looking for a Junior ML Engineer to improve product ranking and demand forecasting pipelines. "
            "Responsibilities: clean and analyze large tabular datasets using Python, Pandas, and SQL; train and evaluate "
            "classification and gradient-boosted models with scikit-learn and XGBoost; run offline A/B metric analyses; "
            "and package inference jobs with reproducible tracking. "
            "Required: Python, statistics, scikit-learn, Pandas, NumPy, SQL, and Git. "
            "Preferred: PyTorch, MLflow, Docker, and cloud notebooks."
        ),
    },
    "devops_cloud": {
        "title": "Cloud / DevOps Engineer",
        "company_style": "Enterprise Infrastructure Vendor",
        "jd": (
            "We need a DevOps Engineer to automate builds, environment provisioning, and service reliability across AWS. "
            "Responsibilities: maintain Terraform infrastructure modules, manage Kubernetes clusters and Helm charts, "
            "author GitHub Actions CI/CD pipelines, configure Prometheus/Grafana alerting dashboards, and harden IAM policies. "
            "Required: Linux administration, Docker, CI/CD, Terraform, networking basics, and bash or Python scripting. "
            "Preferred: AWS EKS, ArgoCD, and incident-response on-call experience."
        ),
    },
    "qa_testing": {
        "title": "QA Automation Engineer",
        "company_style": "Healthcare Scheduling SaaS",
        "jd": (
            "Help safeguard clinical scheduling workflows by expanding automated regression and API test suites. "
            "Responsibilities: design end-to-end Playwright or Cypress scripts, automate REST API contract tests in Postman/pytest, "
            "triage defects in Jira, verify cross-browser accessibility, and gate pull requests in CI. "
            "Required: test automation experience, JavaScript or Python, REST API testing, SQL verification queries, and defect tracking. "
            "Preferred: performance testing with k6 or JMeter and HIPAA privacy awareness."
        ),
    },
    "product_non_cs": {
        "title": "Associate Product Manager",
        "company_style": "Consumer EdTech Platform",
        "jd": (
            "We are seeking an Associate Product Manager to own learner onboarding and retention experiments. "
            "Responsibilities: interview students and teachers, synthesize user feedback into PRDs, prioritize backlog items "
            "with engineering and design leads, define funnel KPIs (activation, weekly retention), and run A/B experiments. "
            "Required: structured problem solving, clear written specs, spreadsheet or SQL funnel analysis, and stakeholder communication. "
            "Preferred: familiarity with Figma, Mixpanel/Amplitude, and prior EdTech or B2C product work."
        ),
    },
}

# Six distinct synthetic candidate archetypes per domain (fit labels stored separately!)
RESUMES = {
    "frontend": [
        (5, "Summary: Frontend Engineer (3 yrs) building React 19, TypeScript, Vite, and Tailwind CSS SaaS dashboards. Skills: React, TypeScript, JavaScript, HTML, CSS, Tailwind CSS, Recharts, Vitest, React Testing Library, Playwright, REST APIs, Git. Experience: Shipped analytics widgets reducing page load time by 34%; maintained component test suites covering 85% of user flows."),
        (4, "Summary: Full-stack web developer with 2.5 years focused on React, JavaScript, Tailwind CSS, and REST APIs. Skills: React, JavaScript, HTML, CSS, Node.js, Express, Bootstrap, Git, Jest. Experience: Built customer reporting tables and responsive mobile views; currently learning TypeScript and Playwright."),
        (3, "Summary: Junior UI developer (1 yr internship) creating static landing pages and basic React forms. Skills: HTML, CSS, JavaScript, basic React, Figma, Git. Experience: Converted marketing mockups into responsive pages and connected one contact form API; limited state management and no automated testing yet."),
        (2, "Summary: Backend Python developer (2 yrs) specializing in REST microservices and relational databases. Skills: Python, FastAPI, PostgreSQL, Docker, Linux, Git, basic HTML. Experience: Designed API schemas and background cron tasks; touched minor admin page templates once."),
        (1, "Summary: Mechanical CAD designer (4 yrs) working with SolidWorks and CNC manufacturing drawings. Skills: AutoCAD, SolidWorks, GD&T, Bill of Materials, Excel, Quality Inspection. Experience: Prepared sheet-metal fabrication packages and coordinated factory floor tolerance checks."),
        (1, "Summary: Retail store shift supervisor managing inventory counts, cashier schedules, and customer returns. Skills: POS Systems, Cash Handling, Merchandising, Team Scheduling, Customer Service. Experience: Trained six seasonal associates and maintained daily stock reconciliation logs."),
    ],
    "backend_python": [
        (5, "Summary: Backend Engineer (4 yrs) delivering Python, FastAPI, Pydantic, PostgreSQL, Redis, and Docker payment APIs. Skills: Python 3, FastAPI, Pydantic, PostgreSQL, SQLAlchemy, Redis, JWT, Rate Limiting, Docker, pytest, Linux, AWS. Experience: Built idempotent webhook ingestion, tuned B-tree indexes cutting p95 latency from 420ms to 110ms, and automated CI tests."),
        (4, "Summary: Python developer (2.5 yrs) building Flask and FastAPI REST services with PostgreSQL. Skills: Python, Flask, FastAPI, PostgreSQL, SQL, Docker, pytest, Git, JWT. Experience: Implemented CRUD microservices and scheduled jobs; limited queue/Redis and latency-monitoring exposure."),
        (3, "Summary: Node.js backend engineer (2 yrs) building Express REST APIs with MongoDB and Prisma. Skills: JavaScript, Node.js, Express, Prisma, SQLite, PostgreSQL, JWT, Docker, basic Python scripting. Experience: Strong API auth and database modeling background, less production Python experience."),
        (2, "Summary: Data analyst (2 yrs) using SQL, Excel, and Python Pandas for weekly executive reporting. Skills: SQL, Pandas, Excel, Tableau, basic Python scripts, PowerPoint. Experience: Automated CSV cleaning scripts; no web framework, API design, or Docker experience."),
        (1, "Summary: Graphic designer producing brand logos, print brochures, and social media graphics. Skills: Adobe Photoshop, Illustrator, InDesign, Typography, Color Theory. Experience: Delivered visual identity packages for twelve small business clients."),
        (1, "Summary: High school biology teacher preparing lab demonstrations and curriculum grading rubrics. Skills: Classroom Management, Lesson Planning, Lab Safety, Student Assessment, Google Classroom. Experience: Taught AP Biology to cohorts of 120 students."),
    ],
    "data_ml": [
        (5, "Summary: ML Engineer (2 yrs) building ranking and demand-forecasting pipelines in Python. Skills: Python, Pandas, NumPy, SQL, scikit-learn, XGBoost, PyTorch, MLflow, Docker, A/B Testing, Statistics. Experience: Trained gradient-boosted churn classifiers (0.86 PR-AUC), tracked runs in MLflow, and evaluated online uplift with experiment cohorts."),
        (4, "Summary: Data Science graduate (1.5 yrs research + internship) focusing on tabular ML in Python. Skills: Python, Pandas, NumPy, scikit-learn, SQL, Matplotlib, Statistics, Jupyter, Git. Experience: Built baseline logistic and random forest models for retail sales forecasting; limited PyTorch and MLflow."),
        (3, "Summary: Business Intelligence analyst (3 yrs) building SQL KPI warehouses and dashboards. Skills: SQL, Power BI, Tableau, Excel, basic Python Pandas, descriptive statistics. Experience: Strong cohort reporting and metric hygiene; no supervised ML model training or deployment yet."),
        (2, "Summary: Frontend React developer (2 yrs) building e-commerce product pages and shopping carts. Skills: React, TypeScript, CSS, Node.js, Git, Google Analytics snippets. Experience: Implemented UI search filters calling an existing backend API; no ML or modeling experience."),
        (1, "Summary: Civil site engineer supervising concrete pours, rebar checks, and survey leveling. Skills: AutoCAD, Surveying, Quantity Estimation, Site Safety, Primavera P6. Experience: Managed residential construction milestones and subcontractor inspections."),
        (1, "Summary: Culinary chef managing prep stations, menu costing, and food hygiene compliance. Skills: Menu Planning, Inventory Rotation, HACCP, Team Leadership, Knife Skills. Experience: Directed evening service for a 70-seat restaurant kitchen."),
    ],
    "devops_cloud": [
        (5, "Summary: Cloud DevOps Engineer (3.5 yrs) running AWS EKS workloads with Terraform and GitHub Actions. Skills: AWS, Terraform, Kubernetes, Helm, Docker, GitHub Actions, ArgoCD, Prometheus, Grafana, Linux, Bash, Python, IAM. Experience: Automated multi-region VPC provisioning, slashed deploy time by 60%, and rotated on-call SRE duties."),
        (4, "Summary: Systems & Build Engineer (2.5 yrs) maintaining Linux servers, Docker Compose, and CI/CD pipelines. Skills: Linux, Docker, GitHub Actions, Jenkins, AWS EC2/S3, Bash, Python, basic Terraform. Experience: Containerized legacy apps and added uptime alerts; learning Kubernetes/Helm."),
        (3, "Summary: Full-stack developer (2 yrs) occasionally deploying Node.js and Python apps via Docker and Render. Skills: Node.js, Python, Docker, Git, basic GitHub Actions, Linux CLI, SQL. Experience: Familiar with container builds and environment variables, no Terraform or Kubernetes production ops."),
        (2, "Summary: IT helpdesk technician (2 yrs) handling Windows laptops, Office 365 accounts, and Wi-Fi tickets. Skills: Active Directory, Windows 11, Hardware Troubleshooting, Ticketing Systems, Customer Support. Experience: Resolved desktop incidents; no IaC, CI/CD, or Linux server automation."),
        (1, "Summary: Copywriter producing SEO blog articles, email newsletters, and ad headlines. Skills: Content Writing, SEO Research, WordPress, Proofreading, Brand Voice. Experience: Authored 80+ product marketing articles for SaaS blogs."),
        (1, "Summary: Hospital pharmacy technician preparing prescriptions and checking dosage records. Skills: Medication Dispensing, Inventory Auditing, Patient Privacy, Billing Codes. Experience: Supported high-volume outpatient pharmacy fulfillment."),
    ],
    "qa_testing": [
        (5, "Summary: QA Automation Engineer (3 yrs) testing regulated web SaaS with Playwright and pytest. Skills: Playwright, Cypress, Python, JavaScript, pytest, Postman, REST API testing, SQL, Jira, CI/CD, k6, Accessibility. Experience: Built 180 automated regression tests cutting manual sign-off time by 70% and verified HIPAA access controls."),
        (4, "Summary: SDET (2 yrs) writing Selenium/Cypress UI checks and Postman API collections. Skills: Cypress, Selenium, JavaScript, Postman, SQL, Jira, GitHub Actions. Experience: Automated login, booking, and billing flows; learning Playwright and load testing with k6."),
        (3, "Summary: Manual QA tester (2.5 yrs) writing test cases, exploring edge cases, and filing Jira bugs. Skills: Manual Testing, Test Plans, Jira, Postman basics, SQL SELECT checks, Cross-browser Testing. Experience: Strong regression rigor; just starting JavaScript automation scripting."),
        (2, "Summary: Backend junior developer (1 yr) writing occasional unit tests alongside feature code. Skills: Java, Spring Boot, SQL, Git, JUnit basics. Experience: Focused on feature implementation; no end-to-end UI or QA process ownership."),
        (1, "Summary: Event coordinator organizing university conferences, vendor booths, and sponsor decks. Skills: Budget Tracking, Vendor Negotiation, Scheduling, Public Speaking, Excel. Experience: Managed logistics for 600-attendee campus symposiums."),
        (1, "Summary: Automotive service technician diagnosing brake systems, engine codes, and alignments. Skills: OBD-II Diagnostics, Brake Repair, Preventative Maintenance, Electrical Systems. Experience: Completed 15+ daily vehicle inspections at a dealership bay."),
    ],
    "product_non_cs": [
        (5, "Summary: Associate Product Manager (2.5 yrs) owning onboarding funnels and retention experiments for a B2C learning app. Skills: PRDs, User Interviews, SQL Funnel Analysis, A/B Testing, Amplitude, Figma, Jira, Stakeholder Alignment. Experience: Redesigned first-day onboarding raising Day-7 retention by 11 percentage points."),
        (4, "Summary: Product Analyst (2 yrs) supporting consumer app PMs with SQL cohorts and experiment readouts. Skills: SQL, Excel, Mixpanel, A/B Testing, User Survey Synthesis, Wireframing, PowerPoint. Experience: Drafted feature briefs and tracked activation KPIs; limited end-to-end roadmap ownership."),
        (3, "Summary: Business Operations Associate (2 yrs) streamlining onboarding checklists and writing SOP documents. Skills: Excel, Google Sheets, Notion, Stakeholder Communication, Process Mapping, Basic SQL. Experience: Coordinated cross-team launches without formal PRD or A/B test ownership."),
        (2, "Summary: Frontend Software Engineer (2 yrs) building React features from designer Figma mocks. Skills: React, TypeScript, CSS, Git, Jira, Figma handoff. Experience: Implemented specs written by PMs; no user-interview or funnel-KPI ownership."),
        (1, "Summary: Embedded firmware intern writing C drivers for microcontroller PWM motor control. Skills: C, STM32, SPI/I2C, Oscilloscope, PCB Soldering, Git. Experience: Debugged timer interrupts for a lab robotics prototype."),
        (1, "Summary: Warehouse forklift operator managing pallet intake, barcode scanning, and dispatch manifests. Skills: Forklift Certification, WMS Scanning, Safety Compliance, Packing, Time Management. Experience: Maintained 99% shipment accuracy across overnight shifts."),
    ],
}


def main():
    pairs = []
    key_records = []
    counter = 1
    for domain, jd_info in JOB_DESCRIPTIONS.items():
        for intended_fit, resume_text in RESUMES[domain]:
            pair_id = f"P{counter:02d}"
            pairs.append({
                "pair_id": pair_id,
                "domain": domain,
                "role_title": jd_info["title"],
                "company_style": jd_info["company_style"],
                "resume_text": resume_text,
                "job_description": jd_info["jd"],
                "review_status": "DRAFT — pending edit/review by person who has not seen scoring code",
            })
            key_records.append({
                "pair_id": pair_id,
                "domain": domain,
                "intended_fit_hidden_from_raters": intended_fit,
            })
            counter += 1

    EVAL_DIR.mkdir(parents=True, exist_ok=True)
    SHEETS_DIR.mkdir(parents=True, exist_ok=True)

    (EVAL_DIR / "e2_pairs.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")
    (EVAL_DIR / "e2_intended_fit_key.json").write_text(json.dumps(key_records, indent=2), encoding="utf-8")

    # Create 3 blind, independently shuffled blank rating sheets (NO intended_fit, NO system scores)
    for rater_idx in (1, 2, 3):
        rng = random.Random(SEED + rater_idx)
        shuffled = list(pairs)
        rng.shuffle(shuffled)
        sheet_path = SHEETS_DIR / f"e2_rater_{rater_idx}.csv"
        with sheet_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow([
                "pair_id",
                "role_title",
                "job_description",
                "resume_text",
                "rating_1_to_5",
                "notes_optional",
            ])
            for p in shuffled:
                writer.writerow([
                    p["pair_id"],
                    p["role_title"],
                    p["job_description"],
                    p["resume_text"],
                    "",
                    "",
                ])

    # Blank E1 label-check sheet
    with (SHEETS_DIR / "e1_label_check.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "pdf_id",
            "source_group",  # synthetic_scripted OR external_human_word_canva_latex
            "template_tool",
            "expected_defects_semicolon",
            "author_verified_yes_no",
            "notes",
        ])

    # Blank E3 faithfulness claim-audit sheet
    with (SHEETS_DIR / "e3_faithfulness_audit.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "pair_id",
            "tone",
            "claim_id",
            "claim_text_from_cover_letter",
            "verdict_SUPPORTED_EXTRAPOLATED_UNSUPPORTED",
            "reviewer_id",
            "evidence_note",
        ])

    print(f"Generated {len(pairs)} draft E2 pairs, hidden fit key, and 5 blank CSV sheets.")


if __name__ == "__main__":
    main()
