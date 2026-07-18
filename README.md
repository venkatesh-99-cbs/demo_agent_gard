# AgentShield AI - Repository Trust Platform

> Build Faster. Validate Smarter. Deploy Safer.

AgentShield AI is an enterprise-grade MVP Repository Trust Platform that evaluates GitHub repositories after every push or on-demand manual scans. The platform detects security vulnerabilities, hardcoded secrets, dependency vulnerabilities, and OWASP Top 10 compliance issues, and translates them into a single, comprehensive **Repository Trust Score** accompanied by automated AI summaries and downloadable PDF/HTML reports.

---

## Features

- **GitHub OAuth Login**: Effortless and secure sign-in with your GitHub account, storing tokens safely to retrieve and list personal repositories.
- **On-Demand Repository Scanning**: Automatic secure cloning of your main/default branch to run high-accuracy localized scanners.
- **Multi-Engine Security Checks**:
  - **Security Validation (SAST)**: Analyzes source code for Injection, Weak Cryptography, Unsafe Deserialization, and Path Traversal.
  - **Secret Detection**: Robust scans for API keys, AWS credentials, OpenAI keys, JWT tokens, `.env` exposure, and private keys.
  - **Dependency Validation**: Scans dependencies using `pip-audit` / `npm audit` equivalents to identify vulnerable packages or packages with active CVEs.
- **OWASP Top 10 Mapping**: Every single issue is cataloged and mapped directly to the appropriate OWASP category.
- **Repository Trust Score**: Weighted trust index:
  - **Security (40%)**
  - **Secrets (30%)**
  - **Dependencies (20%)**
  - **Code Quality (10%)**
- **AI Summary & Recommendations**: Leverages heuristic AI and advanced rule patterns to generate high-quality mitigation checklists and actionable feedback.
- **Deployment Decision**: Auto-evaluates each scan to decide whether the codebase is **Ready to Deploy**, **Needs Review**, or **Block Deployment**.
- **Interactive Reports**: Beautifully structured UI/UX with glassmorphism style, custom metrics, and downloadable **HTML & PDF Reports**.

---

## Technical Stack

- **Frontend**: React (v18), TypeScript, Vite, Tailwind CSS, ShadCN UI, React Router, React Query, Lucide Icons
- **Backend**: Python (v3.10+), FastAPI, SQLAlchemy (SQLite DB), ReportLab (PDF Engine)
- **Scanning Engine Integrations**: Semgrep rules, custom regex/AST analyzers, dependency databases, and pattern matchers.

---

## Directory Structure

```text
.
├── backend/                  # FastAPI Backend Application
│   ├── app/
│   │   ├── api/              # API Endpoints (Auth, Repositories, Scans, Reports, Dashboard)
│   │   ├── core/             # Configuration & DB Session setup
│   │   ├── models/           # SQLAlchemy DB Models (User, Repository, Scan, Finding)
│   │   ├── schemas/          # Pydantic Schemas
│   │   ├── services/         # Scanner, Report Generator, and Auth Services
│   │   └── main.py           # Application Entrypoint
│   ├── requirements.txt      # Python Dependencies
│   └── tests/                # Test suite
├── frontend/                 # React Frontend Application
│   ├── src/
│   │   ├── components/       # Reusable UI Elements (Cards, Charts, Layout, Buttons)
│   │   ├── pages/            # View Pages (Login, Dashboard, Repositories, Scan Result)
│   │   ├── hooks/            # Custom Hooks (useAuth)
│   │   └── main.tsx          # Client Entrypoint
│   ├── vite.config.ts        # Vite Port Configuration (Standard 5173)
│   ├── package.json          # Node Dependencies
│   └── tsconfig.json         # TypeScript Configuration
└── LICENSE                   # MIT License
```

---

## Setup & Running Guide

### 1. Prerequisites
- **Node.js**: `v18+` or higher and `npm`
- **Python**: `v3.10+` or higher with `pip`

### 2. Backend Setup
1. Navigate into the backend folder:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your environment variables (create a `.env` in the backend root or run export):
   ```bash
   export DATABASE_URL="sqlite:///./agentshield.db"
   export GITHUB_CLIENT_ID="your_client_id"
   export GITHUB_CLIENT_SECRET="your_client_secret"
   export GITHUB_REDIRECT_URI="http://localhost:8000/auth/callback"
   ```
4. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The backend will be running at `http://localhost:8000`.

### 3. Frontend Setup
1. Navigate into the frontend folder:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite dev server:
   ```bash
   npm run dev
   ```
   The app is configured to proxy requests to `http://localhost:8000` automatically.
   Open `http://localhost:5173` to explore the AgentShield AI platform.
