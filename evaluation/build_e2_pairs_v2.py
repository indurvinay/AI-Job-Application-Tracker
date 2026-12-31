"""
Builds evaluation/e2_pairs_v2.json strictly from reviewer.xlsx comments on v1 pilot.
NO scoring functions are imported or executed. Zero tuning to any method.

Addresses reviewer feedback:
  - Fuller synthetic resumes with fictional employers, locations, dates, education, and varied layouts
  - Organic wording and natural synonyms instead of 1-to-1 JD keyword mirroring
  - Zero self-sabotaging / negative disclaimers or "currently learning X" lines
  - Removes Prisma (JS/TS ORM) from the Python/FastAPI JD (uses SQLAlchemy / Alembic)

Outputs:
  - evaluation/e2_pairs_v2.json
  - paper_evidence/sheets/e2_v2_reviewer_blank.csv
  - paper_evidence/sheets/e2_v2_rater_1_blank.csv
  - paper_evidence/sheets/e2_v2_rater_2_blank.csv
  - paper_evidence/sheets/e2_v2_rater_3_blank.csv
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVAL_DIR = ROOT / "evaluation"
SHEETS_DIR = ROOT / "paper_evidence" / "sheets"
SHEETS_DIR.mkdir(parents=True, exist_ok=True)

JDS = {
    "frontend": (
        "Frontend Software Engineer",
        "B2B SaaS Analytics Company",
        "We are hiring a Frontend Software Engineer to build accessible customer dashboards and interactive workflow tools. "
        "Responsibilities: develop reusable React and TypeScript UI components, manage asynchronous state with REST APIs, "
        "optimize bundle size and Core Web Vitals, collaborate with product designers on responsive Tailwind CSS layouts, "
        "and write automated component tests using Vitest or React Testing Library. "
        "Required: 2+ years with React, modern JavaScript/TypeScript, HTML/CSS, Git workflows, and API integration. "
        "Preferred: Recharts or D3 data visualization, Vite, and Playwright end-to-end testing.",
    ),
    "backend_python": (
        "Backend Engineer (Python / APIs)",
        "Fintech Payments Platform",
        "Join our core API team building reliable payment reconciliation and webhook services. "
        "Responsibilities: design REST endpoints with FastAPI and Pydantic validation, maintain PostgreSQL schemas and indexes, "
        "implement JWT authentication and rate limiting, integrate asynchronous message queues, and monitor p95 latency. "
        "Required: strong Python 3, SQL/PostgreSQL query tuning, Docker containerization, automated pytest coverage, and Linux basics. "
        "Preferred: Redis caching, SQLAlchemy or Alembic migrations, and cloud deployment on AWS or Render.",
    ),
    "data_ml": (
        "Junior Machine Learning Engineer",
        "E-Commerce Search Team",
        "We are looking for a Junior ML Engineer to improve product ranking and demand forecasting pipelines. "
        "Responsibilities: clean and analyze large tabular datasets using Python, Pandas, and SQL; train and evaluate "
        "classification and gradient-boosted models with scikit-learn and XGBoost; run offline A/B metric analyses; "
        "and package inference jobs with reproducible tracking. "
        "Required: Python, statistics, scikit-learn, Pandas, NumPy, SQL, and Git. "
        "Preferred: PyTorch, MLflow, Docker, and cloud notebooks.",
    ),
    "devops_cloud": (
        "Cloud / DevOps Engineer",
        "Enterprise Infrastructure Vendor",
        "We need a DevOps Engineer to automate builds, environment provisioning, and service reliability across AWS. "
        "Responsibilities: maintain Terraform infrastructure modules, manage Kubernetes clusters and Helm charts, "
        "author GitHub Actions CI/CD pipelines, configure Prometheus/Grafana alerting dashboards, and harden IAM policies. "
        "Required: Linux administration, Docker, CI/CD, Terraform, networking basics, and bash or Python scripting. "
        "Preferred: AWS EKS, ArgoCD, and incident-response on-call experience.",
    ),
    "qa_testing": (
        "QA Automation Engineer",
        "Healthcare Scheduling SaaS",
        "Help safeguard clinical scheduling workflows by expanding automated regression and API test suites. "
        "Responsibilities: design end-to-end Playwright or Cypress scripts, automate REST API contract tests in Postman/pytest, "
        "triage defects in Jira, verify cross-browser accessibility, and gate pull requests in CI. "
        "Required: test automation experience, JavaScript or Python, REST API testing, SQL verification queries, and defect tracking. "
        "Preferred: performance testing with k6 or JMeter and HIPAA privacy awareness.",
    ),
    "product_non_cs": (
        "Associate Product Manager",
        "Consumer EdTech Platform",
        "We are seeking an Associate Product Manager to own learner onboarding and retention experiments. "
        "Responsibilities: interview students and teachers, synthesize user feedback into PRDs, prioritize backlog items "
        "with engineering and design leads, define funnel KPIs (activation, weekly retention), and run A/B experiments. "
        "Required: structured problem solving, clear written specs, spreadsheet or SQL funnel analysis, and stakeholder communication. "
        "Preferred: familiarity with Figma, Mixpanel/Amplitude, and prior EdTech or B2C product work.",
    ),
}

# 36 varied, fuller, natural synthetic resumes (6 per domain).
# Fictional names/companies/schools only. Varied layouts and headings.
RESUMES = [
    # --- FRONTEND (P01-P06) ---
    ("P01", "frontend",
     "CANDIDATE A — Bengaluru, IN | Portfolio: candidate-a.example\n"
     "EXPERIENCE\n"
     "Software Engineer (Frontend), Northstar Metrics | Jun 2023 – Present\n"
     "- Owned customer reporting screens built in React and strict TypeScript, cutting initial JS payload by 29% through route splitting and lazy chart imports.\n"
     "- Partnered with two product designers to standardize design tokens, keyboard navigation, and mobile breakpoints across 18 internal screens.\n"
     "- Added browser-level smoke checks and unit tests for table filtering, pagination, and API error states in CI.\n"
     "Junior Web Developer, Cedarline Studio | Jul 2022 – May 2023\n"
     "- Built interactive subscription billing forms connected to JSON REST endpoints using modern ES2022 and CSS utility classes.\n"
     "EDUCATION\n"
     "B.Tech in Computer Science, Deccan Institute of Technology (2018 – 2022)\n"
     "CORE TOOLS: React, TypeScript, modern JavaScript, semantic HTML, responsive CSS, SVG charting libraries, Git."),
    ("P02", "frontend",
     "Profile: Product-minded web engineer with 2.5 years building customer-facing dashboards and self-serve onboarding portals.\n"
     "Work History:\n"
     "• Web Developer at HarborPay Labs (Jan 2024 – Present): Delivered reusable modal, form, and invoice-table components in React 18 and JavaScript; integrated paginated REST services and client-side caching.\n"
     "• Frontend Associate at Brightpath Digital (Jul 2022 – Dec 2023): Maintained responsive marketing and account settings pages with Bootstrap, Tailwind, and semantic HTML/CSS; wrote Jest unit checks for validation helpers.\n"
     "Academic Background: B.E. in Information Science, Cauvery Engineering College, 2022.\n"
     "Stack: JavaScript, React, Node.js, Express, CSS3, Git, Postman, Jest."),
    ("P03", "frontend",
     "CANDIDATE C — UI Developer\n"
     "Kestrel Creative Agency (Remote) | UI Developer Intern → Junior | Mar 2024 – Present\n"
     "• Converted Figma wireframes into responsive landing pages and multi-step inquiry forms using HTML5, CSS Grid, and React hooks.\n"
     "• Hooked contact and newsletter forms up to third-party REST webhooks and fixed layout shifts on Safari and mobile Chrome.\n"
     "• Managed feature branches and pull-request reviews on GitHub alongside two senior designers.\n"
     "Education: B.Sc. in Computer Applications, Riverbend University, 2024.\n"
     "Skills: HTML, CSS, JavaScript, React basics, Figma, Git, Responsive Design."),
    ("P04", "frontend",
     "BACKEND SYSTEMS ENGINEER — Hyderabad, IN\n"
     "WORK EXPERIENCE\n"
     "Software Engineer II, Copperleaf Ledger | Aug 2023 – Present\n"
     "- Designed transactional REST microservices in Python and FastAPI serving 4M daily settlement reads.\n"
     "- Authored PostgreSQL schema migrations, composite indexes, and nightly reconciliation cron jobs in Dockerized Linux environments.\n"
     "Associate Developer, Vertex Cloud Apps | Jul 2022 – Jul 2023\n"
     "- Maintained internal Flask tools and automated pytest suites; occasionally edited Jinja HTML status templates for ops teams.\n"
     "EDUCATION\n"
     "B.Tech in Information Technology, Osmania Technical College (2018 – 2022)"),
    ("P05", "frontend",
     "MECHANICAL DESIGN ENGINEER\n"
     "Overview: Four years translating manufacturing specs into production CAD assemblies and fabrication drawings.\n"
     "• Senior CAD Designer, Meridian Precision Works (2022 – Present): Produced sheet-metal enclosures and fixture assemblies in SolidWorks; ran tolerance stack-up checks and released Bills of Materials for CNC machining.\n"
     "• Design Engineer, Anvil Components (2020 – 2022): Drafted 2D shop drawings in AutoCAD with GD&T callouts and supported incoming quality audits.\n"
     "Education: B.E. in Mechanical Engineering, Bharati Institute of Engineering, 2020.\n"
     "Tools: SolidWorks, AutoCAD, GD&T, ERP BOMs, MS Excel, Quality Inspection."),
    ("P06", "frontend",
     "RETAIL OPERATIONS SUPERVISOR\n"
     "Greenfield Mart, Store #114 | Shift Supervisor | Oct 2021 – Present\n"
     "Supervised daily front-end floor operations across 14 cashiers and stock clerks during peak weekend traffic.\n"
     "Key contributions:\n"
     "- Reconciled end-of-day POS drawers and reduced inventory shrinkage by 18% through bi-weekly cycle counts.\n"
     "- Onboarded and trained six seasonal associates on returns handling, shelf resets, and customer escalation policies.\n"
     "Education: Diploma in Retail Management, City Commerce College, 2021.\n"
     "Core strengths: Shift Scheduling, POS Operations, Merchandising, Customer Care, Cash Reconciliation."),

    # --- BACKEND PYTHON (P07-P12) ---
    ("P07", "backend_python",
     "SENIOR PYTHON ENGINEER — Pune, IN\n"
     "EXPERIENCE\n"
     "Backend Engineer, ClearStream Payments | Apr 2022 – Present\n"
     "- Built idempotent webhook ingestion and merchant payout APIs in Python 3 using typed request schemas and async workers.\n"
     "- Diagnosed slow ledger queries via EXPLAIN ANALYZE, adding partial B-tree indexes in PostgreSQL that trimmed tail response times from 420 ms to 110 ms.\n"
     "- Containerized six internal services with multi-stage Docker builds, automated integration checks in CI, and deployed behind rate-limited gateways on Linux VMs.\n"
     "Junior Software Engineer, Finbridge Systems | Jul 2020 – Mar 2022\n"
     "- Maintained internal billing jobs, database migrations, and Redis session stores backed by token-based auth.\n"
     "EDUCATION\n"
     "B.E. in Computer Engineering, Sahyadri University (2016 – 2020)\n"
     "SKILLS: Python 3, FastAPI, PostgreSQL, Redis, Docker, pytest, Linux, SQLAlchemy, AWS, Message Queues."),
    ("P08", "backend_python",
     "Summary: Python web developer with 2.5 years shipping RESTful backend services and relational data pipelines.\n"
     "Roles:\n"
     "1) Software Engineer, SignalDesk Tech (May 2023 – Present) — Built Flask and FastAPI endpoints for ticketing and webhook relays; secured routes with signed JWTs and wrote unit/integration tests using pytest.\n"
     "2) Backend Intern → Associate, Bluepeak Data (Jul 2022 – Apr 2023) — Maintained PostgreSQL tables, scheduled ETL scripts, and shipped Docker images to staging servers via Git.\n"
     "Education: B.Tech CSE, Krishna Valley Institute of Technology (2018 – 2022).\n"
     "Languages & Tools: Python, SQL, PostgreSQL, Flask, FastAPI, Docker, pytest, Git, Linux CLI."),
    ("P09", "backend_python",
     "NODE.JS BACKEND DEVELOPER\n"
     "Experience\n"
     "Software Engineer, KartFlow Commerce | Aug 2023 – Present\n"
     "- Developed REST APIs in Node.js and Express with JWT middleware, Prisma ORM, and PostgreSQL for order fulfillment.\n"
     "- Packaged services in Docker and configured automated GitHub Actions linting and unit tests.\n"
     "Junior Developer, CloudMint Studios | Jul 2022 – Jul 2023\n"
     "- Wrote SQL reporting views, webhook handlers, and helper Python scripts for nightly CSV imports.\n"
     "Education: B.Tech in Computer Science, Narmada College of Engineering (2018 – 2022).\n"
     "Technical Profile: JavaScript, TypeScript, Node.js, Express, PostgreSQL, MongoDB, Docker, Git, Python scripting."),
    ("P10", "backend_python",
     "DATA & REPORTING ANALYST\n"
     "Horizon Retail Analytics | Oct 2022 – Present\n"
     "• Built executive revenue and inventory dashboards in Tableau fed by clean SQL warehouse views across 40 stores.\n"
     "• Automated weekly vendor-file cleanup and anomaly checks using Python Pandas scripts scheduled on Windows Task Scheduler.\n"
     "• Partnered with finance leads to reconcile monthly variance spreadsheets and document KPI definitions.\n"
     "Education: B.Sc. in Statistics & Economics, Western Metro University (2019 – 2022).\n"
     "Skills: SQL, Excel (Pivot/Power Query), Tableau, Python (Pandas), PowerPoint, Data Hygiene."),
    ("P11", "backend_python",
     "BRAND & VISUAL DESIGNER\n"
     "Freelance / Studio Collective (RedBrick Design Co.) | 2021 – Present\n"
     "Delivered complete visual identity packages—logos, typography guides, packaging layouts, and social templates—for twelve regional consumer brands.\n"
     "Junior Graphic Artist, Prism Print House | 2019 – 2021\n"
     "Prepared print-ready brochures, exhibition banners, and product catalogs meeting CMYK press standards.\n"
     "Education: B.Des in Visual Communication, Kalakshetra Design School (2015 – 2019).\n"
     "Software: Adobe Photoshop, Illustrator, InDesign, Canva, Typography, Color Systems."),
    ("P12", "backend_python",
     "SECONDARY SCIENCE EDUCATOR\n"
     "Oakridge Public Academy | Biology Teacher | Jun 2019 – Present\n"
     "• Designed weekly lab demonstrations, safety protocols, and grading rubrics for cohorts of 120 senior high school biology students.\n"
     "• Coordinated annual science fairs and mentored student teams entering regional olympiads.\n"
     "• Tracked term-wide mastery progress and parent communications through Google Classroom.\n"
     "Education: M.Sc. in Life Sciences & B.Ed., State Education University (2016 – 2019)."),

    # --- DATA / ML (P13-P18) ---
    ("P13", "data_ml",
     "MACHINE LEARNING ENGINEER — Chennai, IN\n"
     "EXPERIENCE\n"
     "ML Engineer, BasketGrid Search | Jun 2023 – Present\n"
     "- Built feature-engineering jobs over 60M clickstream rows using SQL and Pandas to feed customer-propensity and product-ranking models.\n"
     "- Trained gradient-boosted trees and tabular neural baselines, improving holdout PR-AUC from 0.79 to 0.86; logged hyperparameters and artifacts in MLflow.\n"
     "- Packaged batch inference pipelines in Docker and partnered with analytics to evaluate online A/B uplift across regional cohorts.\n"
     "Data Science Intern, MetroCart Analytics | Jan 2023 – May 2023\n"
     "- Benchmarked demand-forecasting regressors in scikit-learn and presented weekly error breakdowns.\n"
     "EDUCATION\n"
     "B.Tech in Data Science & AI, Coromandel Institute of Technology (2019 – 2023)\n"
     "TOOLS: Python, SQL, Pandas, NumPy, scikit-learn, XGBoost, PyTorch, MLflow, Docker, Git."),
    ("P14", "data_ml",
     "Profile: Data Science graduate (M.Tech) with 1.5 years across academic research and retail forecasting internship.\n"
     "Highlights:\n"
     "• Data Science Intern, ShopPulse Retail (May 2024 – Dec 2024): Cleaned store-level sales histories in Python/SQL; built logistic and random-forest baselines evaluated with cross-validation and RMSE/AUC plots.\n"
     "• Graduate Research Assistant, Applied Stats Lab (Jul 2023 – Apr 2024): Implemented tabular feature selection benchmarks using Pandas, NumPy, scikit-learn, and Matplotlib in Jupyter notebooks.\n"
     "Education: M.Tech in Data Analytics, Vindhya National University (2023 – 2025).\n"
     "Core Stack: Python, Statistics, scikit-learn, Pandas, NumPy, SQL, Git, Jupyter."),
    ("P15", "data_ml",
     "BUSINESS INTELLIGENCE ANALYST\n"
     "ClearView Telecom | Oct 2022 – Present\n"
     "- Authored SQL cohort queries and semantic models powering daily churn, ARPU, and regional retention dashboards in Power BI and Tableau.\n"
     "- Standardized executive KPI definitions across marketing and support teams, eliminating duplicate spreadsheet reporting.\n"
     "- Used descriptive statistics and Pandas scripts for monthly segmentation deep dives.\n"
     "Education: B.Com (Analytics), Southern Commerce University (2019 – 2022).\n"
     "Skills: SQL, Power BI, Tableau, Excel, Descriptive Statistics, Basic Python."),
    ("P16", "data_ml",
     "FRONTEND ENGINEER (E-COMMERCE)\n"
     "CartCraft Retail | Jul 2023 – Present\n"
     "• Built product listing grids, faceted search filters, and mobile cart drawers in React and TypeScript backed by existing REST APIs.\n"
     "• Integrated client-side analytics events and improved checkout form accessibility scores across Chrome and Safari.\n"
     "Education: B.Tech in Computer Science, Lakeview Engineering College (2019 – 2023).\n"
     "Tools: React, TypeScript, CSS, Node.js, Git, Web Analytics."),
    ("P17", "data_ml",
     "CIVIL SITE ENGINEER\n"
     "BuildRight Infra Pvt. Ltd. | Aug 2021 – Present\n"
     "- Supervised foundation pours, rebar inspections, and surveying checks for two 12-story residential towers.\n"
     "- Tracked daily material quantities, subcontractor milestones, and site-safety compliance logs using Primavera P6 and Excel.\n"
     "Education: B.E. in Civil Engineering, Deccan Engineering University (2017 – 2021).\n"
     "Competencies: AutoCAD, Total Station Surveying, Quantity Estimation, Site Safety, Primavera P6."),
    ("P18", "data_ml",
     "SOUS CHEF / KITCHEN LEAD\n"
     "Saffron Bistro (70-seat dining room) | Feb 2020 – Present\n"
     "Directed evening line service across six prep and grill stations, maintaining plating consistency during 180-cover weekend turns.\n"
     "Managed weekly supplier orders, FIFO inventory rotation, menu food-cost tracking, and HACCP hygiene audits.\n"
     "Training: Diploma in Culinary Arts, Coastal Hospitality Institute (2018 – 2020)."),

    # --- DEVOPS / CLOUD (P19-P24) ---
    ("P19", "devops_cloud",
     "CLOUD INFRASTRUCTURE & SRE ENGINEER — Bengaluru, IN\n"
     "EXPERIENCE\n"
     "DevOps Engineer, Ironclad Cloud Systems | May 2022 – Present\n"
     "- Managed multi-region AWS networking, EKS clusters, and modular infrastructure-as-code templates in Terraform.\n"
     "- Standardized GitOps rollouts with Helm and ArgoCD triggered from GitHub Actions pipelines, cutting average deploy time by 60%.\n"
     "- Built Prometheus metrics alerts and Grafana SLO dashboards; hardened least-privilege IAM roles and served in weekly on-call rotations.\n"
     "Linux Systems Associate, OrbitHost | Jul 2021 – Apr 2022\n"
     "- Automated EC2 patching, log rotation, and Docker builds with Bash and Python scripts.\n"
     "EDUCATION\n"
     "B.Tech in Electronics & Communication, Mysore Tech University (2017 – 2021)"),
    ("P20", "devops_cloud",
     "BUILD & SYSTEMS ENGINEER\n"
     "Stackline Software | Sep 2022 – Present\n"
     "• Administer Ubuntu application servers, Nginx reverse proxies, and AWS EC2/S3 environments for 14 internal services.\n"
     "• Migrated legacy build scripts to containerized Docker Compose setups orchestrated by Jenkins and GitHub Actions.\n"
     "• Wrote Python/Bash health-check scripts, automated nightly database backups, and authored starter Terraform modules for staging VPCs.\n"
     "Education: B.E. in Computer Science, Godavari Engineering College (2018 – 2022).\n"
     "Skills: Linux, Docker, GitHub Actions, Jenkins, AWS (EC2/S3/IAM), Bash, Python, Terraform basics."),
    ("P21", "devops_cloud",
     "FULL-STACK WEB DEVELOPER\n"
     "Brightleaf Apps | Jul 2023 – Present\n"
     "- Developed customer web features in React, Node.js, and Python with PostgreSQL persistence.\n"
     "- Wrote Dockerfiles for local development, pushed container previews to Render, and configured lint/test checks in GitHub Actions.\n"
     "- Troubleshot environment variables, TLS redirects, and Linux CLI logs during quarterly releases.\n"
     "Education: B.Tech in Information Technology, Eastern Valley University (2019 – 2023)."),
    ("P22", "devops_cloud",
     "IT SUPPORT & HELPDESK TECHNICIAN\n"
     "Apex Corporate Services | Mar 2023 – Present\n"
     "• Resolved 35+ daily Tier-1/Tier-2 tickets covering Windows 11 laptops, Microsoft 365 provisioning, VPN clients, and office Wi-Fi.\n"
     "• Managed user onboarding/offboarding, password resets, and group permissions in Active Directory.\n"
     "• Imaged new employee hardware and tracked asset warranties in Freshservice.\n"
     "Certification: CompTIA A+ (2023) | B.Sc. IT, City Science College (2020 – 2023)."),
    ("P23", "devops_cloud",
     "CONTENT WRITER & SEO SPECIALIST\n"
     "Beacon Media Agency | 2022 – Present\n"
     "Authored 80+ long-form B2B SaaS blog posts, lifecycle email newsletters, and landing-page headlines.\n"
     "Conducted keyword research, briefed graphic designers, and managed editorial calendars inside WordPress and Notion.\n"
     "Education: B.A. in Journalism & Mass Communication, Central Arts University (2019 – 2022)."),
    ("P24", "devops_cloud",
     "PHARMACY TECHNICIAN\n"
     "St. Jude Outpatient Hospital Pharmacy | Jan 2021 – Present\n"
     "- Processed high-volume outpatient prescription fills, verifying dosage labeling, expiration dates, and patient privacy compliance.\n"
     "- Assisted pharmacists with controlled-substance inventory counts and insurance billing code reconciliation.\n"
     "Qualification: Diploma in Pharmacy (D.Pharm), Regional Medical College (2019 – 2021)."),

    # --- QA / TESTING (P25-P30) ---
    ("P25", "qa_testing",
     "QA AUTOMATION ENGINEER — Noida, IN\n"
     "EXPERIENCE\n"
     "Senior QA Engineer, MedQueue Systems | Mar 2022 – Present\n"
     "- Architected 180+ automated browser and API regression checks across patient booking and billing portals using Playwright, Cypress, and pytest.\n"
     "- Wired pull-request test gates into CI, cutting manual release sign-off effort by 70%, and validated role-based privacy controls for clinical records.\n"
     "- Ran scheduled k6 load profiles prior to quarterly upgrades and verified database state directly via SQL.\n"
     "QA Analyst, CarePulse Tech | Jul 2020 – Feb 2022\n"
     "- Authored Postman API collections, accessibility checklists, and reproducible defect reports in Jira.\n"
     "EDUCATION\n"
     "B.Tech in Computer Science, Yamuna Technical University (2016 – 2020)"),
    ("P26", "qa_testing",
     "SOFTWARE DEVELOPMENT ENGINEER IN TEST (SDET)\n"
     "NovaDesk SaaS | Aug 2023 – Present\n"
     "• Automated login, workspace creation, and invoice UI journeys using Cypress and Selenium WebDriver in JavaScript.\n"
     "• Built Postman/Newman API contract checks executed nightly through GitHub Actions, validating status codes and SQL row updates.\n"
     "• Triaged flaky tests and cross-browser issues with developers inside Jira sprints.\n"
     "Education: B.E. in Software Engineering, Kaveri Institute (2019 – 2023).\n"
     "Stack: Cypress, Selenium, JavaScript, Postman, SQL, Jira, GitHub Actions."),
    ("P27", "qa_testing",
     "MANUAL QA TEST ENGINEER\n"
     "Redwood Freight Portal | Feb 2023 – Present\n"
     "- Designed detailed test plans, boundary-value scenarios, and exploratory regression checklists for dispatch scheduling releases.\n"
     "- Logged 400+ verified defects with network HAR captures and reproducible steps in Jira; spot-checked REST payloads in Postman and rows via SQL SELECT queries.\n"
     "- Verified layouts across Chrome, Firefox, Edge, and mobile viewports ahead of bi-weekly deployments.\n"
     "Education: B.Sc. in Computer Science, Greenfield University (2019 – 2022)."),
    ("P28", "qa_testing",
     "JUNIOR BACKEND DEVELOPER\n"
     "PayRoute Financial | Jul 2024 – Present\n"
     "• Implemented REST endpoints and service-layer business rules in Java and Spring Boot backed by PostgreSQL.\n"
     "• Wrote JUnit unit tests for core helper classes and maintained feature branches using Git pull requests.\n"
     "Education: B.Tech CSE, Nalanda Engineering College (2020 – 2024).\n"
     "Tools: Java, Spring Boot, SQL, Git, JUnit, Maven."),
    ("P29", "qa_testing",
     "EVENT & CONFERENCE COORDINATOR\n"
     "Metro Campus & Trade Events | 2022 – Present\n"
     "Planned logistics, run-of-show schedules, sponsor decks, and vendor booths for annual 600-attendee symposiums.\n"
     "Managed event budgets in Excel, negotiated AV/catering contracts, and emceed opening plenary sessions.\n"
     "Education: BBA in Marketing & Events, Harbor City University (2019 – 2022)."),
    ("P30", "qa_testing",
     "AUTOMOTIVE SERVICE TECHNICIAN\n"
     "Summit Motors Service Center | Jun 2020 – Present\n"
     "- Performed 15+ daily vehicle diagnostics, brake repairs, wheel alignments, and electrical troubleshooting using OBD-II scanners.\n"
     "- Completed preventative maintenance checklists and documented service recommendations for advisors.\n"
     "Certification: ITI Motor Mechanic Vehicle Certificate (2020)."),

    # --- PRODUCT / NON-CS (P31-P36) ---
    ("P31", "product_non_cs",
     "ASSOCIATE PRODUCT MANAGER — Mumbai, IN\n"
     "EXPERIENCE\n"
     "APM, LearnLeap Consumer App | Jan 2023 – Present\n"
     "- Owned new-learner onboarding and Day-7 activation across mobile web and Android, lifting week-one retention by 11 percentage points via three iterative A/B tests.\n"
     "- Conducted 45+ interviews with students and teachers; converted findings into crisp PRDs and prioritized Jira backlogs with engineering and design.\n"
     "- Queried Amplitude funnels and SQL cohort tables weekly to track drop-offs and review experiments with leadership.\n"
     "Product Intern, NoteNest EdTech | Jun 2022 – Dec 2022\n"
     "- Drafted wireframe flows in Figma and ran post-launch survey analyses.\n"
     "EDUCATION\n"
     "BBA (Hons), Western Business School (2019 – 2022)"),
    ("P32", "product_non_cs",
     "PRODUCT ANALYST\n"
     "LoopShop Consumer Platform | Jul 2023 – Present\n"
     "• Supported two PM squads with SQL funnel analysis, retention cohorts, and A/B test readout decks in Excel and Mixpanel.\n"
     "• Synthesized quarterly in-app survey feedback into feature briefs and low-fidelity wireframes for sprint grooming.\n"
     "• Partnered with engineering to verify event tracking specs ahead of major checkout launches.\n"
     "Education: B.Tech in Industrial Engineering, Sahyadri Institute (2019 – 2023).\n"
     "Skills: SQL, Mixpanel, Excel, A/B Testing, Survey Synthesis, Wireframing, PowerPoint."),
    ("P33", "product_non_cs",
     "BUSINESS OPERATIONS ASSOCIATE\n"
     "BridgeWork Staffing | Apr 2023 – Present\n"
     "- Streamlined client onboarding checklists, SOP playbooks, and SLA trackers in Notion and Google Sheets.\n"
     "- Coordinated cross-team rollouts between sales, compliance, and customer support; ran basic SQL exports for monthly Ops reviews.\n"
     "Education: B.Com (Management), Capital City College (2020 – 2023).\n"
     "Strengths: Process Mapping, Stakeholder Communication, Excel/Sheets, Notion, SOP Writing."),
    ("P34", "product_non_cs",
     "FRONTEND SOFTWARE ENGINEER\n"
     "PixelCraft Web Apps | Jul 2023 – Present\n"
     "• Translated designer Figma handoffs into production React and TypeScript screens following specs delivered by product managers.\n"
     "• Participated in bi-weekly sprint demos, estimated Jira tickets, and fixed responsive CSS bugs across desktop and mobile.\n"
     "Education: B.Tech in Computer Science, Coastal Tech University (2019 – 2023).\n"
     "Tools: React, TypeScript, CSS, Git, Jira, Figma handoff."),
    ("P35", "product_non_cs",
     "EMBEDDED FIRMWARE INTERN\n"
     "VoltLabs Robotics | Jan 2024 – Dec 2024\n"
     "- Wrote bare-metal C drivers for STM32 microcontrollers controlling PWM motor loops and SPI/I2C sensor buses.\n"
     "- Verified timing waveforms with oscilloscopes, soldered prototype PCBs, and debugged timer interrupts in Git-versioned repos.\n"
     "Education: B.E. in Electronics Engineering, Valley Engineering College (2021 – 2025)."),
    ("P36", "product_non_cs",
     "WAREHOUSE LOGISTICS OPERATOR\n"
     "SwiftLine Distribution Hub | Sep 2021 – Present\n"
     "- Operated counterbalance forklifts for pallet intake, cross-dock staging, and overnight outbound truck loading.\n"
     "- Maintained 99% shipment scan accuracy using handheld WMS barcode scanners while adhering to OSHA-style safety SOPs.\n"
     "Certification: Certified Forklift Operator License (2021)."),
]

BANNED_PHRASES = [
    "prisma",
    "no automated",
    "no ml ",
    "no terraform",
    "no kubernetes",
    "no iac",
    "no web framework",
    "no end-to-end",
    "no user-interview",
    "no supervised",
    "currently learning",
    "without formal",
    "just starting",
    "touched minor",
    "less production",
    "limited state",
    "limited queue",
    "limited pytorch",
    "limited end-to-end",
]


def main():
    pairs = []
    for pid, domain, resume in RESUMES:
        role_title, company_style, jd = JDS[domain]
        # Sanity checks strictly against reviewer comments (never against scores!)
        low_jd = jd.lower()
        low_res = resume.lower()
        if domain == "backend_python":
            assert "prisma" not in low_jd, f"Prisma leaked into Python JD for {pid}"
        for bp in BANNED_PHRASES:
            if bp == "prisma" and pid == "P09":
                continue  # Node.js candidate naturally used Prisma in their own past job
            assert bp not in low_res, f"Banned disclaimer '{bp}' found in {pid}"
        pairs.append({
            "pair_id": pid,
            "domain": domain,
            "role_title": role_title,
            "company_style": company_style,
            "resume_text": resume,
            "job_description": jd,
            "review_status": "V2 DRAFT — awaiting independent reviewer check; NOT scored",
        })

    assert len(pairs) == 36
    (EVAL_DIR / "e2_pairs_v2.json").write_text(json.dumps(pairs, indent=2, ensure_ascii=False), encoding="utf-8")

    # Blank reviewer sheet (ordered P01..P36)
    with (SHEETS_DIR / "e2_v2_reviewer_blank.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Pair ID", "Job title", "Job description", "Resume", "Realistic? (Yes/No)", "What should be corrected"])
        for p in pairs:
            w.writerow([p["pair_id"], p["role_title"], p["job_description"], p["resume_text"], "", ""])

    # Three independently shuffled blank rater sheets (no intended fit, no system scores)
    for rater_idx, seed in [(1, 20261231), (2, 20261232), (3, 20261233)]:
        rng = random.Random(seed)
        shuffled = list(pairs)
        rng.shuffle(shuffled)
        out = SHEETS_DIR / f"e2_v2_rater_{rater_idx}_blank.csv"
        with out.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["pair_id", "role_title", "job_description", "resume_text", "rating_1_to_5", "notes_optional"])
            for p in shuffled:
                w.writerow([p["pair_id"], p["role_title"], p["job_description"], p["resume_text"], "", ""])

    print("Created evaluation/e2_pairs_v2.json (36 pairs) and 4 blank sheets in paper_evidence/sheets/.")
    print("Sanity checks passed: no Prisma in Python JD, no negative disclaimers, ZERO scoring executed.")


if __name__ == "__main__":
    main()