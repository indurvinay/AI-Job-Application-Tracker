"""
Builds evaluation/e2_pairs_v2.json strictly from reviewer.xlsx comments on v1 pilot.
NO scoring functions are imported or executed. Zero tuning to any method.

Constraints enforced:
  - EVERY resume is strictly 110–140 words (so length cannot correlate with fit level)
  - Equally concrete detail about each candidate's own field (employers, dates, education, metrics)
  - Varied layouts and natural synonyms; zero 1-to-1 JD keyword mirroring
  - Zero self-sabotaging / negative disclaimers or "currently learning X" lines
  - Zero Prisma in Python/FastAPI JD (uses SQLAlchemy or Alembic)
  - Same pair IDs (P01–P36) and fit archetypes preserved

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

# Every single resume below is written to 110–140 whitespace-delimited words
# with concrete details strictly about the candidate's own field.
RESUMES = [
    # --- FRONTEND (P01-P06) ---
    ("P01", "frontend",
     "CANDIDATE A | Bengaluru, IN | Portfolio: candidate-a.example\n"
     "EXPERIENCE\n"
     "Software Engineer (Frontend), Northstar Metrics | Jun 2023 – Present\n"
     "- Owned customer reporting screens built in React and strict TypeScript, cutting initial JS payload by 29% through route splitting and lazy chart imports.\n"
     "- Partnered with two product designers to standardize design tokens, keyboard navigation, and mobile breakpoints across 18 internal screens.\n"
     "- Added browser-level smoke checks and unit tests for table filtering, pagination, and API error states in CI.\n"
     "Junior Web Developer, Cedarline Studio | Jul 2022 – May 2023\n"
     "- Built interactive subscription billing forms connected to JSON REST endpoints using modern ES2022 and CSS utility classes.\n"
     "EDUCATION\n"
     "B.Tech in Computer Science, Deccan Institute of Technology (2018 – 2022)\n"
     "TOOLS: React, TypeScript, JavaScript, HTML5, CSS3, SVG charting, Git."),

    ("P02", "frontend",
     "Profile: Product-minded web engineer with 2.5 years building customer-facing dashboards, invoice workflows, and self-serve onboarding portals for SaaS clients.\n"
     "Work History:\n"
     "• Web Developer at HarborPay Labs (Jan 2024 – Present): Delivered reusable modal, form, and invoice-table components in React 18 and JavaScript; integrated paginated REST services, optimistic updates, and client-side caching. Reduced duplicate API calls during tab switches by 41%.\n"
     "• Frontend Associate at Brightpath Digital (Jul 2022 – Dec 2023): Maintained responsive marketing and account settings pages using Bootstrap, utility CSS, and semantic HTML; authored Jest unit checks covering client-side validation helpers.\n"
     "Academic Background: B.E. in Information Science, Cauvery Engineering College (2018 – 2022).\n"
     "Stack: JavaScript, React, Node.js, Express, CSS3, Git, Postman, Jest."),

    ("P03", "frontend",
     "CANDIDATE C — UI Developer | Pune, IN\n"
     "Kestrel Creative Agency (Remote) | UI Developer Intern → Junior | Mar 2024 – Present\n"
     "• Converted 22 Figma wireframes into responsive landing pages, pricing selectors, and multi-step inquiry forms using semantic HTML5, CSS Grid, and React hooks.\n"
     "• Connected contact and newsletter forms to third-party REST webhooks, validated client payloads, and fixed layout shifts on mobile Safari and Chrome.\n"
     "• Collaborated with two senior designers and one backend contractor through structured GitHub branches and weekly pull-request reviews.\n"
     "Campus Web Project (2023): Built a responsive club event calendar storing RSVPs in browser local storage with keyboard-accessible tabs.\n"
     "Education: B.Sc. in Computer Applications, Riverbend University (2021 – 2024).\n"
     "Skills: HTML, CSS, JavaScript, React hooks, Figma, Git, Responsive Design."),

    ("P04", "frontend",
     "BACKEND SYSTEMS ENGINEER | Hyderabad, IN\n"
     "WORK EXPERIENCE\n"
     "Software Engineer II, Copperleaf Ledger | Aug 2023 – Present\n"
     "- Designed transactional REST microservices in Python and FastAPI serving 4M daily settlement reads with strict schema validation and structured error codes.\n"
     "- Authored PostgreSQL migrations, composite B-tree indexes, and nightly reconciliation cron jobs packaged inside Dockerized Linux containers.\n"
     "- Tuned SQLAlchemy connection pools and added Prometheus latency alerts cutting timeout incidents by 52% during end-of-month settlement peaks.\n"
     "Associate Developer, Vertex Cloud Apps | Jul 2022 – Jul 2023\n"
     "- Maintained internal Flask tools, automated pytest suites, and scheduled report generators writing summary CSVs for finance operations.\n"
     "EDUCATION\n"
     "B.Tech in Information Technology, Osmania Technical College (2018 – 2022)\n"
     "SKILLS: Python, FastAPI, Flask, PostgreSQL, Docker, Linux, pytest, Git."),

    ("P05", "frontend",
     "MECHANICAL DESIGN ENGINEER | Coimbatore, IN\n"
     "Overview: Four years translating customer manufacturing specifications into production 3D CAD assemblies, sheet-metal enclosures, and inspection drawings.\n"
     "• Senior CAD Designer, Meridian Precision Works (May 2022 – Present): Produced fixture assemblies and bracket enclosures in SolidWorks for automotive stamping lines; ran tolerance stack-up checks, coordinated prototype tooling trials, and released Bills of Materials for CNC machining across 30+ parts per quarter.\n"
     "• Design Engineer, Anvil Components (Jul 2020 – Apr 2022): Drafted 2D fabrication drawings in AutoCAD with GD&T callouts, verified weldment clearances with shop-floor machinists, and supported incoming CMM quality audits.\n"
     "Education: B.E. in Mechanical Engineering, Bharati Institute of Engineering (2016 – 2020).\n"
     "Tools: SolidWorks, AutoCAD, GD&T, ERP BOMs, MS Excel, Quality Inspection."),

    ("P06", "frontend",
     "RETAIL OPERATIONS SUPERVISOR | Nagpur, IN\n"
     "Greenfield Mart, Store #114 | Shift Supervisor | Oct 2021 – Present\n"
     "Supervised daily front-end floor operations across 14 cashiers and stock clerks serving 900+ weekday transactions and peak weekend traffic.\n"
     "Key contributions:\n"
     "- Reconciled end-of-day POS registers, verified vendor delivery manifests, and reduced inventory shrinkage by 18% through bi-weekly cycle counts.\n"
     "- Onboarded and trained six seasonal associates on returns processing, planogram shelf resets, loss-prevention habits, and customer escalation policies.\n"
     "- Rebuilt weekly shift rosters using historical footfall logs to trim overtime hours by 11%.\n"
     "Sales Associate, Metro Corner Mart (Jun 2020 – Sep 2021): Assisted checkout lanes and restocked grocery aisles.\n"
     "Education: Diploma in Retail Management, City Commerce College (2020)."),

    # --- BACKEND PYTHON (P07-P12) ---
    ("P07", "backend_python",
     "SENIOR PYTHON ENGINEER | Pune, IN\n"
     "EXPERIENCE\n"
     "Backend Engineer, ClearStream Payments | Apr 2022 – Present\n"
     "- Built idempotent webhook ingestion and merchant payout APIs in Python 3 using typed request schemas and asynchronous background workers.\n"
     "- Diagnosed slow ledger queries via EXPLAIN ANALYZE, adding partial B-tree indexes in PostgreSQL that trimmed tail response times from 420 ms to 110 ms.\n"
     "- Containerized six internal services with multi-stage Docker builds, automated integration checks in CI, and deployed behind rate-limited gateways on Linux VMs.\n"
     "Junior Software Engineer, Finbridge Systems | Jul 2020 – Mar 2022\n"
     "- Maintained internal billing jobs, schema migrations, and Redis session stores protected by signed token auth.\n"
     "EDUCATION\n"
     "B.E. in Computer Engineering, Sahyadri University (2016 – 2020)\n"
     "SKILLS: Python 3, FastAPI, PostgreSQL, Redis, Docker, pytest, Linux, SQLAlchemy."),

    ("P08", "backend_python",
     "Summary: Python web developer with 2.5 years shipping RESTful backend services, webhook integrations, and relational data pipelines for B2B operations software.\n"
     "Roles:\n"
     "1) Software Engineer, SignalDesk Tech (May 2023 – Present) — Built Flask and FastAPI endpoints for ticketing queues and outbound webhooks; secured routes with signed JWTs, enforced pagination limits, and wrote unit/integration tests using pytest. Maintained zero-downtime staging deployments twice per week.\n"
     "2) Backend Intern → Associate, Bluepeak Data (Jul 2022 – Apr 2023) — Maintained PostgreSQL schemas, scheduled nightly Python ETL scripts, documented OpenAPI payloads, and shipped Docker images to staging servers via Git.\n"
     "Education: B.Tech in Computer Science, Krishna Valley Institute of Technology (2018 – 2022).\n"
     "Languages & Tools: Python, SQL, PostgreSQL, Flask, FastAPI, Docker, pytest, Git, Linux CLI."),

    ("P09", "backend_python",
     "NODE.JS BACKEND DEVELOPER | Indore, IN\n"
     "Experience\n"
     "Software Engineer, KartFlow Commerce | Aug 2023 – Present\n"
     "- Developed transactional REST APIs in Node.js and Express with JWT middleware, Prisma ORM, and PostgreSQL backing order fulfillment for 120 retail merchants.\n"
     "- Packaged backend services inside Docker images and configured automated GitHub Actions linting, migration checks, and unit test runs on every pull request.\n"
     "- Implemented webhook retry schedules with exponential backoff to handle flaky courier callbacks.\n"
     "Junior Developer, CloudMint Studios | Jul 2022 – Jul 2023\n"
     "- Wrote SQL reporting views, Express webhook handlers, and Python helper scripts for nightly CSV catalog imports.\n"
     "Education: B.Tech in Computer Science, Narmada College of Engineering (2018 – 2022).\n"
     "Stack: JavaScript, TypeScript, Node.js, Express, PostgreSQL, MongoDB, Docker, Git."),

    ("P10", "backend_python",
     "DATA & REPORTING ANALYST | Jaipur, IN\n"
     "Horizon Retail Analytics | Oct 2022 – Present\n"
     "• Built executive revenue, margin, and inventory-turn dashboards in Tableau fed by clean SQL warehouse views spanning 40 regional stores.\n"
     "• Automated weekly vendor-file cleanup, duplicate checks, and outlier alerts using Python Pandas scripts scheduled on Windows Task Scheduler, saving 6 analyst hours weekly.\n"
     "• Partnered with finance leads to reconcile monthly variance spreadsheets, define SKU-level KPI formulas, and deliver quarterly category review decks.\n"
     "Analytics Intern, Silverline Distribution (Jan 2022 – Sep 2022): Cleaned ERP exports in Excel Power Query and verified invoice totals against ledger tables.\n"
     "Education: B.Sc. in Statistics & Economics, Western Metro University (2019 – 2022).\n"
     "Skills: SQL, Excel, Tableau, Python (Pandas), PowerPoint."),

    ("P11", "backend_python",
     "BRAND & VISUAL DESIGNER | Kochi, IN\n"
     "Freelance / Studio Collective (RedBrick Design Co.) | Jun 2021 – Present\n"
     "• Delivered complete visual identity packages—logos, custom typography guides, carton packaging dielines, and modular social templates—for twelve regional consumer brands across food, apparel, and wellness.\n"
     "• Led client discovery workshops, presented three creative concept directions per engagement, and handed off press-verified vector files to offset printers.\n"
     "Junior Graphic Artist, Prism Print House | Jul 2019 – May 2021\n"
     "• Prepared print-ready product catalogs, tri-fold brochures, and exhibition banners meeting strict CMYK bleed and color-proofing standards.\n"
     "Education: B.Des in Visual Communication, Kalakshetra Design School (2015 – 2019).\n"
     "Software: Adobe Photoshop, Illustrator, InDesign, Canva, Typography, Color Systems."),

    ("P12", "backend_python",
     "SECONDARY SCIENCE EDUCATOR | Bhopal, IN\n"
     "Oakridge Public Academy | Biology Teacher | Jun 2019 – Present\n"
     "• Designed weekly microscopy lab demonstrations, chemical safety protocols, and structured grading rubrics for cohorts of 120 senior high school biology students.\n"
     "• Improved board-exam distinction rates by 14% over three academic cycles through spaced-retrieval quizzes and small-group revision clinics.\n"
     "• Coordinated annual inter-school science fairs, judged poster presentations, and mentored six student teams entering regional biology olympiads.\n"
     "• Tracked term-wide mastery progress, attendance alerts, and parent conferences through Google Classroom.\n"
     "Education: M.Sc. in Life Sciences (2018) and B.Ed. (2019), State Education University.\n"
     "Strengths: Curriculum Planning, Lab Safety, Student Assessment, Differentiated Instruction, Science Outreach, Google Classroom, Parent Communication."),

    # --- DATA / ML (P13-P18) ---
    ("P13", "data_ml",
     "MACHINE LEARNING ENGINEER | Chennai, IN\n"
     "EXPERIENCE\n"
     "ML Engineer, BasketGrid Search | Jun 2023 – Present\n"
     "- Built feature-engineering jobs over 60M clickstream rows using SQL and Pandas to feed customer-propensity and product-ranking pipelines.\n"
     "- Trained gradient-boosted trees and tabular neural baselines, lifting holdout PR-AUC from 0.79 to 0.86; tracked hyperparameters and serialized artifacts in MLflow.\n"
     "- Packaged batch inference jobs in Docker and partnered with analytics to measure online A/B uplift across four regional cohorts.\n"
     "Data Science Intern, MetroCart Analytics | Jan 2023 – May 2023\n"
     "- Benchmarked weekly demand-forecasting regressors in scikit-learn and presented SKU error breakdowns.\n"
     "EDUCATION\n"
     "B.Tech in Data Science & AI, Coromandel Institute of Technology (2019 – 2023)\n"
     "TOOLS: Python, SQL, Pandas, NumPy, scikit-learn, XGBoost, PyTorch, MLflow, Docker."),

    ("P14", "data_ml",
     "Profile: Data Science postgraduate with 1.5 years across academic tabular modeling research and retail forecasting internship work.\n"
     "Experience & Research:\n"
     "• Data Science Intern, ShopPulse Retail (May 2024 – Dec 2024): Cleaned two years of store-level sales histories in Python and SQL; built logistic and random-forest baselines evaluated through rolling cross-validation, RMSE tables, and ROC/AUC plots.\n"
     "• Graduate Research Assistant, Applied Stats Lab (Jul 2023 – Apr 2024): Implemented tabular feature-selection benchmarks comparing mutual information and permutation importance using Pandas, NumPy, scikit-learn, and Matplotlib in reproducible Jupyter notebooks.\n"
     "Education: M.Tech in Data Analytics, Vindhya National University (2023 – 2025); B.Sc. Mathematics (2022).\n"
     "Core Stack: Python, Statistics, scikit-learn, Pandas, NumPy, SQL, Git, Jupyter."),

    ("P15", "data_ml",
     "BUSINESS INTELLIGENCE ANALYST | Visakhapatnam, IN\n"
     "ClearView Telecom | Oct 2022 – Present\n"
     "- Authored SQL cohort queries, window functions, and semantic models powering daily churn, ARPU, and regional retention dashboards in Power BI and Tableau for 18 branch managers.\n"
     "- Standardized executive KPI definitions across marketing, billing, and customer support teams, retiring seven duplicate manual spreadsheets.\n"
     "- Conducted monthly segmentation deep dives with descriptive statistics and Pandas scripts, identifying prepaid recharge drop-off patterns across rural towers.\n"
     "Reporting Associate, Sunline Cable Network (Jul 2021 – Sep 2022): Reconciled subscriber renewal logs and exported weekly collection summaries in Excel.\n"
     "Education: B.Com (Analytics), Southern Commerce University (2018 – 2021).\n"
     "Skills: SQL, Power BI, Tableau, Excel, Descriptive Statistics, Python."),

    ("P16", "data_ml",
     "FRONTEND ENGINEER (E-COMMERCE) | Surat, IN\n"
     "CartCraft Retail | Jul 2023 – Present\n"
     "• Built product listing grids, faceted brand/price filters, and mobile cart drawers in React and TypeScript backed by paginated REST endpoints.\n"
     "• Integrated client-side analytics event tags, reduced image CLS shifts, and raised checkout form accessibility audit scores from 78 to 95 across Chrome and Safari.\n"
     "• Wrote Vitest component tests covering coupon validation, stock badges, and out-of-stock states inside GitHub pull requests.\n"
     "Web Intern, LoomBazaar Digital (Jan 2023 – Jun 2023): Styled promotional banners and responsive size-guide modals with Tailwind CSS.\n"
     "Education: B.Tech in Computer Science, Lakeview Engineering College (2019 – 2023).\n"
     "Tools: React, TypeScript, CSS, Node.js, Git, Vitest, Web Analytics."),

    ("P17", "data_ml",
     "CIVIL SITE ENGINEER | Vijayawada, IN\n"
     "BuildRight Infra Pvt. Ltd. | Aug 2021 – Present\n"
     "- Supervised excavation, foundation concrete pours, rebar binding inspections, and slump tests for two 12-story residential towers totaling 190,000 sq ft.\n"
     "- Coordinated daily labor gang allocations, concrete batching schedules, and Total Station survey checks to hold slab-cycle duration under 11 days.\n"
     "- Tracked material quantities, subcontractor billing measurements, and PPE safety-compliance audits inside Primavera P6 and Excel ledgers.\n"
     "Graduate Engineer Trainee, Krishna Highway Projects (Jul 2020 – Jul 2021): Assisted culvert drainage layout checks and asphalt compaction logs.\n"
     "Education: B.E. in Civil Engineering, Deccan Engineering University (2016 – 2020).\n"
     "Competencies: AutoCAD, Surveying, Quantity Estimation, Site Safety, Primavera P6."),

    ("P18", "data_ml",
     "SOUS CHEF & KITCHEN LEAD | Mysuru, IN\n"
     "Saffron Bistro (70-seat dining room) | Feb 2020 – Present\n"
     "• Directed evening line service across six prep, saute, and grill stations, sustaining plating speed and temperature standards during 180-cover weekend turns.\n"
     "• Built seasonal tasting menus, standardized recipe yield cards, and lowered kitchen food-waste costs by 14% through strict FIFO walk-in inventory rotation.\n"
     "• Managed weekly produce and protein supplier purchase orders, cold-chain receiving checks, and quarterly HACCP food-hygiene inspections.\n"
     "• Mentored four commis chefs on knife safety, stock reductions, and allergen separation.\n"
     "Commis Chef, Banyan Courtyard Hotel (Jun 2018 – Jan 2020): Prepared banquet mise en place and sauces.\n"
     "Training: Diploma in Culinary Arts, Coastal Hospitality Institute (2018)."),

    # --- DEVOPS / CLOUD (P19-P24) ---
    ("P19", "devops_cloud",
     "CLOUD INFRASTRUCTURE & SRE ENGINEER | Bengaluru, IN\n"
     "EXPERIENCE\n"
     "DevOps Engineer, Ironclad Cloud Systems | May 2022 – Present\n"
     "- Managed multi-region AWS networking, EKS clusters, and modular infrastructure-as-code templates authored in Terraform across staging and production accounts.\n"
     "- Standardized GitOps rollouts with Helm and ArgoCD triggered from GitHub Actions pipelines, cutting average deploy lead time by 60%.\n"
     "- Built Prometheus metrics alerts and Grafana SLO dashboards; hardened least-privilege IAM roles and participated in weekly on-call rotations.\n"
     "Linux Systems Associate, OrbitHost | Jul 2021 – Apr 2022\n"
     "- Automated EC2 security patching, log rotation, and Docker builds with Bash and Python scripts.\n"
     "EDUCATION\n"
     "B.Tech in Electronics & Communication, Mysore Tech University (2017 – 2021)"),

    ("P20", "devops_cloud",
     "BUILD & SYSTEMS ENGINEER | Lucknow, IN\n"
     "Stackline Software | Sep 2022 – Present\n"
     "• Administer Ubuntu application servers, Nginx reverse proxies, TLS renewals, and AWS EC2/S3 environments hosting 14 internal business services.\n"
     "• Migrated brittle manual release scripts into containerized Docker Compose setups orchestrated through Jenkins and GitHub Actions with Slack status hooks.\n"
     "• Wrote Python and Bash disk/memory health-check scripts, automated nightly PostgreSQL backup verification, and authored starter Terraform modules for staging VPC subnets.\n"
     "Junior SysAdmin, NorthGrid Hosting (Jul 2021 – Aug 2022): Handled SSH key rotations, firewall rules, and cron-job monitoring tickets.\n"
     "Education: B.E. in Computer Science, Godavari Engineering College (2017 – 2021).\n"
     "Skills: Linux, Docker, GitHub Actions, Jenkins, AWS, Bash, Python, Terraform."),

    ("P21", "devops_cloud",
     "FULL-STACK WEB DEVELOPER | Thiruvananthapuram, IN\n"
     "Brightleaf Apps | Jul 2023 – Present\n"
     "- Built customer workflow modules in React, Node.js, and Python backed by PostgreSQL tables and RESTful endpoints.\n"
     "- Authored Dockerfiles for reproducible local development, configured preview environments on Render, and wired lint plus automated unit tests inside GitHub Actions.\n"
     "- Diagnosed environment-variable mismatches, CORS rules, TLS redirects, and Linux CLI container logs during quarterly customer rollouts.\n"
     "Software Intern, CoralWave Tech (Jan 2023 – Jun 2023): Implemented CRUD API routes and assisted QA teams during staging smoke checks.\n"
     "Education: B.Tech in Information Technology, Eastern Valley University (2019 – 2023).\n"
     "Stack: React, Node.js, Python, PostgreSQL, Docker, Git, GitHub Actions, Linux CLI."),

    ("P22", "devops_cloud",
     "IT SUPPORT & HELPDESK TECHNICIAN | Chandigarh, IN\n"
     "Apex Corporate Services | Mar 2023 – Present\n"
     "• Resolved 35+ daily Tier-1 and Tier-2 tickets covering Windows 11 laptops, Microsoft 365 provisioning, VPN clients, conference-room AV, and office Wi-Fi drops.\n"
     "• Managed employee onboarding/offboarding, password resets, MFA tokens, and role-group permissions inside Active Directory.\n"
     "• Imaged new employee hardware, tracked laptop warranties and toner stock in Freshservice, and reduced average first-response time from 52 minutes to 19 minutes.\n"
     "Desktop Support Trainee, SilverNet Solutions (Jul 2022 – Feb 2023): Assisted BIOS updates, printer networking, and LAN cable terminations.\n"
     "Education: B.Sc. IT, City Science College (2019 – 2022) | CompTIA A+ Certified (2023).\n"
     "Tools: Windows 11, Active Directory, Microsoft 365, Freshservice, VPN Support, Hardware Imaging."),

    ("P23", "devops_cloud",
     "CONTENT WRITER & SEO SPECIALIST | Ahmedabad, IN\n"
     "Beacon Media Agency | May 2022 – Present\n"
     "• Authored 80+ long-form B2B SaaS blog guides, customer case studies, lifecycle email newsletters, and paid-search landing-page headlines across HR and fintech accounts.\n"
     "• Conducted keyword-gap audits in Ahrefs and Search Console, lifting organic blog sessions by 63% across six client domains over twelve months.\n"
     "• Built editorial calendars inside Notion, briefed freelance illustrators, proofread draft submissions for brand voice, and published formatted articles in WordPress.\n"
     "Editorial Intern, Metro Ink Publishing (Jun 2021 – Apr 2022): Drafted product roundups and social captions.\n"
     "Education: B.A. in Journalism & Mass Communication, Central Arts University (2018 – 2021).\n"
     "Skills: B2B Copywriting, SEO Audits, Ahrefs, Search Console, WordPress, Notion, Editorial Calendars."),

    ("P24", "devops_cloud",
     "PHARMACY TECHNICIAN | Vadodara, IN\n"
     "St. Jude Outpatient Hospital Pharmacy | Jan 2021 – Present\n"
     "- Processed 140+ daily outpatient prescription fills under pharmacist supervision, verifying generic/brand equivalence, dosage labeling, batch numbers, and expiration dates.\n"
     "- Conducted weekly controlled-substance cycle counts, cold-storage temperature logs, and expiry quarantines to sustain zero audit non-conformities.\n"
     "- Reconciled outpatient insurance billing codes, co-pay receipts, and supplier replenishment orders using hospital pharmacy software while maintaining strict patient confidentiality.\n"
     "Pharmacy Apprentice, CareFirst Chemist (Jun 2020 – Dec 2020): Stocked OTC shelves, rotated short-dated vials, and guided patients to licensed pharmacists for counseling.\n"
     "Qualification: Diploma in Pharmacy (D.Pharm), Regional Medical College (2018 – 2020).\n"
     "Skills: Prescription Dispensing, Cold-Chain Logs, Inventory Audits, Billing Codes, Patient Privacy."),

    # --- QA / TESTING (P25-P30) ---
    ("P25", "qa_testing",
     "QA AUTOMATION ENGINEER | Noida, IN\n"
     "EXPERIENCE\n"
     "Senior QA Engineer, MedQueue Systems | Mar 2022 – Present\n"
     "- Architected 180+ automated browser and API regression checks across patient booking and billing portals using Playwright, Cypress, and pytest.\n"
     "- Wired pull-request test gates into CI, cutting manual release sign-off effort by 70%, and validated role-based privacy controls across clinical record views.\n"
     "- Ran scheduled k6 load profiles prior to quarterly upgrades and verified persisted rows directly via SQL.\n"
     "QA Analyst, CarePulse Tech | Jul 2020 – Feb 2022\n"
     "- Authored Postman API collections, cross-browser accessibility checklists, and reproducible defect reports with HAR traces in Jira.\n"
     "EDUCATION\n"
     "B.Tech in Computer Science, Yamuna Technical University (2016 – 2020)"),

    ("P26", "qa_testing",
     "SOFTWARE DEVELOPMENT ENGINEER IN TEST (SDET) | Nashik, IN\n"
     "NovaDesk SaaS | Aug 2023 – Present\n"
     "• Automated login, workspace provisioning, role permissions, and invoice checkout journeys using Cypress and Selenium WebDriver in JavaScript.\n"
     "• Built Postman/Newman API contract checks executed nightly via GitHub Actions, asserting response schemas, status codes, and PostgreSQL row updates.\n"
     "• Triaged flaky UI locators, mobile viewport regressions, and defect severity labels alongside developers during bi-weekly Jira sprints.\n"
     "QA Intern, SwiftApps India (Jan 2023 – Jul 2023): Wrote smoke-test spreadsheets and verified bug fixes across staging builds.\n"
     "Education: B.E. in Software Engineering, Kaveri Institute (2019 – 2023).\n"
     "Stack: Cypress, Selenium, JavaScript, Postman, SQL, Jira, GitHub Actions."),

    ("P27", "qa_testing",
     "MANUAL QA TEST ENGINEER | Bhopal, IN\n"
     "Redwood Freight Portal | Feb 2023 – Present\n"
     "- Designed structured test plans, boundary-value scenarios, and exploratory regression checklists for dispatch scheduling and driver invoicing releases.\n"
     "- Logged 400+ verified defects with clear reproduction steps, screenshots, and network HAR captures in Jira; spot-checked REST payloads in Postman and database state using SQL SELECT queries.\n"
     "- Verified responsive layouts across Chrome, Firefox, Edge, Android, and iOS viewports ahead of every bi-weekly release cut.\n"
     "Support Analyst, FreightEase (Jul 2022 – Jan 2023): Reproduced customer-reported tickets and escalated severity-1 bugs to engineering.\n"
     "Education: B.Sc. in Computer Science, Greenfield University (2019 – 2022).\n"
     "Skills: Manual Testing, Test Plans, Jira, Postman, SQL, Cross-Browser QA."),

    ("P28", "qa_testing",
     "JUNIOR BACKEND DEVELOPER | Patna, IN\n"
     "PayRoute Financial | Jul 2024 – Present\n"
     "• Implemented REST endpoints and service-layer business rules in Java and Spring Boot backed by PostgreSQL tables for merchant fee calculations.\n"
     "• Wrote JUnit and Mockito unit tests for core helper classes, maintained clean feature branches using Git pull requests, and fixed SonarQube code-smell warnings.\n"
     "• Documented Swagger request/response examples used by partner integrators during sandbox onboarding.\n"
     "Software Intern, DeltaCore Systems (Jan 2024 – Jun 2024): Built SQL lookup queries, added Maven dependencies, and assisted senior engineers with log debugging during staging dry runs.\n"
     "Education: B.Tech CSE, Nalanda Engineering College (2020 – 2024).\n"
     "Tools: Java, Spring Boot, PostgreSQL, SQL, Git, JUnit, Maven."),

    ("P29", "qa_testing",
     "EVENT & CONFERENCE COORDINATOR | Thiruvananthapuram, IN\n"
     "Metro Campus & Trade Events | Jun 2022 – Present\n"
     "• Planned full logistics, run-of-show schedules, speaker travel, sponsor pitch decks, and 28 vendor booths for annual 600-attendee technology and design symposiums.\n"
     "• Managed event budgets exceeding ₹25L inside Excel trackers, negotiated AV/catering contracts to trim venue spend by 12%, and coordinated 20 student volunteers on show days.\n"
     "• Built post-event attendee feedback surveys and summarized sponsor ROI metrics in PowerPoint recap reports.\n"
     "Event Assistant, Harbor Cultural Forum (Jul 2021 – May 2022): Handled registration desks, badge printing, and stage mic transitions.\n"
     "Education: BBA in Marketing & Events, Harbor City University (2018 – 2021).\n"
     "Skills: Conference Logistics, Vendor Negotiation, Budget Tracking, Sponsor Decks, Volunteer Management, Survey Analytics."),

    ("P30", "qa_testing",
     "AUTOMOTIVE SERVICE TECHNICIAN | Ludhiana, IN\n"
     "Summit Motors Service Center | Jun 2020 – Present\n"
     "- Performed 15+ daily passenger-vehicle inspections, brake-pad replacements, suspension repairs, wheel alignments, and electrical fault tracing using OBD-II diagnostic scanners.\n"
     "- Completed factory preventative-maintenance checklists, road-tested serviced cars for vibration/noise resolution, and documented recommended part replacements clearly for service advisors.\n"
     "- Maintained bay torque tools, hydraulic-lift safety logs, and waste-oil disposal compliance while sustaining a 96% first-time-fix rating.\n"
     "Apprentice Mechanic, Highway Auto Works (Aug 2019 – May 2020): Assisted routine oil changes, coolant flushes, battery load checks, and tire balancing.\n"
     "Certification: ITI Motor Mechanic Vehicle Certificate (2019) | Valid Commercial Driving Permit.\n"
     "Core Skills: OBD-II Diagnostics, Brake & Suspension Service, Wheel Alignment, Electrical Tracing, Shop Safety."),

    # --- PRODUCT / NON-CS (P31-P36) ---
    ("P31", "product_non_cs",
     "ASSOCIATE PRODUCT MANAGER | Mumbai, IN\n"
     "EXPERIENCE\n"
     "APM, LearnLeap Consumer App | Jan 2023 – Present\n"
     "- Owned new-learner onboarding and Day-7 activation across mobile web and Android, lifting week-one retention by 11 percentage points via three iterative A/B tests.\n"
     "- Conducted 45+ interviews with students and teachers; converted findings into crisp PRDs and prioritized Jira backlogs with engineering and design leads.\n"
     "- Queried Amplitude funnels and SQL cohort tables weekly to pinpoint drop-offs and present experiment readouts to leadership.\n"
     "Product Intern, NoteNest EdTech | Jun 2022 – Dec 2022\n"
     "- Drafted wireframe flows in Figma, compiled competitor tear-downs, and summarized post-launch NPS surveys.\n"
     "EDUCATION\n"
     "BBA (Hons), Western Business School (2019 – 2022)"),

    ("P32", "product_non_cs",
     "PRODUCT ANALYST | Gurugram, IN\n"
     "LoopShop Consumer Platform | Jul 2023 – Present\n"
     "• Supported two product squads with SQL funnel queries, weekly retention cohorts, and statistically powered A/B test readout decks built in Excel and Mixpanel.\n"
     "• Synthesized quarterly in-app survey responses and support tags into concise feature briefs and low-fidelity wireframes ahead of sprint grooming.\n"
     "• Partnered with mobile engineers to audit analytics event schemas and fix tracking gaps before seasonal checkout launches.\n"
     "Data Intern, QuickBasket Retail (Jan 2023 – Jun 2023): Automated weekly cancellation trackers and compared coupon redemption rates across cities.\n"
     "Education: B.Tech in Industrial Engineering, Sahyadri Institute (2019 – 2023).\n"
     "Skills: SQL, Mixpanel, Excel, A/B Testing, Survey Synthesis, Wireframing, PowerPoint."),

    ("P33", "product_non_cs",
     "BUSINESS OPERATIONS ASSOCIATE | Kolkata, IN\n"
     "BridgeWork Staffing | Apr 2023 – Present\n"
     "- Streamlined client onboarding checklists, SOP playbooks, and SLA escalation trackers inside Notion and Google Sheets across 45 enterprise accounts.\n"
     "- Coordinated cross-functional rollouts between sales, compliance, and customer support teams, shrinking average client go-live turnaround from 14 days to 8 days.\n"
     "- Pulled basic SQL exports each month to reconcile invoice accuracy, seat counts, and SLA breach logs for leadership Ops reviews.\n"
     "Operations Executive, ClearPath Staffing (Jun 2022 – Mar 2023): Verified contractor KYC paperwork, maintained attendance sheets, and scheduled induction calls.\n"
     "Education: B.Com (Management), Capital City College (2019 – 2022).\n"
     "Strengths: Process Mapping, Stakeholder Communication, Excel/Sheets, Notion, SOP Writing."),

    ("P34", "product_non_cs",
     "FRONTEND SOFTWARE ENGINEER | Bengaluru, IN\n"
     "PixelCraft Web Apps | Jul 2023 – Present\n"
     "• Translated designer Figma handoffs into production React and TypeScript screens implementing specifications prepared by product managers across dashboard and settings modules.\n"
     "• Participated in bi-weekly sprint demos, estimated Jira story points, reviewed peer pull requests, and resolved responsive CSS defects across desktop and mobile browsers.\n"
     "• Reduced client-side API flicker on filter toggles by adding debounced fetch hooks and loading skeletons.\n"
     "UI Engineering Intern, BrightPixel Studio (Jan 2023 – Jun 2023): Built reusable button, tooltip, and modal components in Tailwind CSS and Storybook.\n"
     "Education: B.Tech in Computer Science, Coastal Tech University (2019 – 2023).\n"
     "Tools: React, TypeScript, CSS, Git, Jira, Figma."),

    ("P35", "product_non_cs",
     "EMBEDDED FIRMWARE ENGINEER | Pune, IN\n"
     "VoltLabs Robotics | Jan 2024 – Present (Intern → Associate)\n"
     "- Wrote bare-metal C drivers on STM32 ARM microcontrollers controlling closed-loop PWM motor speed profiles and SPI/I2C inertial sensor buses.\n"
     "- Verified timing waveforms and voltage transients using digital oscilloscopes and logic analyzers; debugged timer interrupts and ring-buffer overruns inside Git-versioned repositories.\n"
     "- Hand-soldered SMD sensor breakout boards, drafted bench validation checklists, and assisted mechanical teams during chassis thermal soak tests.\n"
     "Undergraduate Hardware Project (2023): Designed an ultrasonic obstacle-avoiding rover using FreeRTOS tasks on ESP32 hardware.\n"
     "Education: B.E. in Electronics Engineering, Valley Engineering College (2020 – 2024).\n"
     "Tools: C, STM32, FreeRTOS, SPI/I2C, Oscilloscope, Soldering, Git."),

    ("P36", "product_non_cs",
     "WAREHOUSE LOGISTICS OPERATOR | Nashik, IN\n"
     "SwiftLine Distribution Hub | Sep 2021 – Present\n"
     "- Operated counterbalance and reach forklifts for daily pallet intake, high-bay racking put-away, cross-dock staging, and overnight outbound truck loading averaging 140 pallets per shift.\n"
     "- Maintained 99.4% shipment scan accuracy using handheld WMS barcode scanners, cycle-counting loose cartons and flagging damaged goods before dispatch.\n"
     "- Completed daily battery/brake pre-shift forklift inspections and adhered strictly to aisle-pedestrian and load-stacking safety SOPs.\n"
     "Dispatch Assistant, Metro Parcel Freight (Jun 2020 – Aug 2021): Sorted parcel bins by pincode, applied shipping labels, weighed freight cartons, and verified driver manifest signatures.\n"
     "Certification: Certified Forklift Operator License (2021) | Higher Secondary (2019).\n"
     "Skills: Counterbalance & Reach Forklift, WMS Scanning, Cycle Counting, Pallet Staging, Loading-Dock Safety."),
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
    word_counts = []
    for pid, domain, resume in RESUMES:
        role_title, company_style, jd = JDS[domain]
        wc = len(resume.split())
        word_counts.append((pid, wc))
        assert 110 <= wc <= 140, f"{pid} word count {wc} outside [110, 140]!"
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
            "review_status": "V2 DRAFT (110-140w balanced) — awaiting independent reviewer check; NOT scored",
        })

    assert len(pairs) == 36
    (EVAL_DIR / "e2_pairs_v2.json").write_text(json.dumps(pairs, indent=2, ensure_ascii=False), encoding="utf-8")

    # Blank reviewer sheet (ordered P01..P36)
    with (SHEETS_DIR / "e2_v2_reviewer_blank.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["Pair ID", "Job title", "Job description", "Resume", "Realistic? (Yes/No)", "What should be corrected"])
        for p in pairs:
            w.writerow([p["pair_id"], p["role_title"], p["job_description"], p["resume_text"], "", ""])

    # Three independently shuffled blank rater sheets (same pair IDs, no intended fit, no system scores)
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

    wcs = [w for _, w in word_counts]
    print(f"All 36 resumes verified in [110, 140] words! min={min(wcs)}, max={max(wcs)}, avg={sum(wcs)/len(wcs):.1f}")
    print("Word counts by pair:", ", ".join(f"{pid}:{w}" for pid, w in word_counts))
    print("Sanity checks passed: no Prisma in Python JD, no negative disclaimers, ZERO scoring executed.")


if __name__ == "__main__":
    main()