# NeuroFuzz AI 🛡️

NeuroFuzz AI is an advanced, intelligent security fuzzing and vulnerability intelligence platform specifically tailored for the healthcare sector. It proactively identifies vulnerabilities in healthcare REST APIs, Electronic Health Record (EHR) systems, and data pipelines before they can be exploited.

By combining real-time API fuzzing with AI-driven remediation and business intelligence, NeuroFuzz AI bridges the gap between offensive security testing and executive risk management.

---

## ✨ Core Features

### 1. Active REST API Fuzzing Engine
- **Target External APIs:** Point the fuzzer at any real, external REST API URL to begin live testing.
- **Asynchronous Payload Delivery:** Built on `httpx` to deliver massive concurrent batches of malicious payloads (e.g., SQLi, BOLA/IDOR patterns, Authorization Bypasses).
- **Live Telemetry:** Monitor real-time executions per second, latency, CPU/Memory heap usage, and active crash streams on the dashboard.

### 2. EHR Database Defense
- **Live MongoDB Integration:** Upload patient records (CSV, Excel, PDF, DOCX) directly into a live MongoDB database.
- **Mass Assignment & IDOR Testing:** The engine uses real patient schemas to test for deep logic flaws, such as accessing medical records without proper `owner_id` authorization.

### 3. NeuroIntel (Security Intelligence & Compliance)
- **Compliance Heatmaps:** Automatically maps discovered vulnerabilities (like Buffer Overflows or SQLi) to specific regulatory clauses (HIPAA, DPDP, FDA Pre-market) and estimates fine exposure.
- **ROI Calculator:** Calculates the exact Return on Investment of deploying NeuroFuzz AI compared to the cost of a data breach and manual penetration testing.
- **Hospital Legacy Risk Score (LRS):** Evaluates the overall security posture of the healthcare infrastructure.

### 4. AI Remediation & Deep Analysis
- **Crash Contextualization:** Hands off live API crashes to the NeuroFuzz AI Analyzer to determine the root cause, CWE category, and exploitability.
- **Actionable Roadmaps:** Generates immediate patch snippets and long-term architectural mitigation strategies for development teams.

---

## 🛠️ Technology Stack

- **Frontend:** React, Vite, Tailwind CSS, Framer Motion, Recharts
- **Backend:** Python 3.11, FastAPI, Uvicorn, WebSockets, HTTPX
- **Database:** MongoDB (`pymongo`)

---

## 🚀 Getting Started

### Prerequisites
- Node.js (v18+)
- Python 3.10+
- MongoDB Community Server (Running on `localhost:27017`)

### 1. Start the Backend (FastAPI)
Navigate to the `api` directory, install the requirements, and start the server:
```bash
cd api
pip install -r requirements.txt
python main.py
```
*The backend will run on `http://127.0.0.1:8000`.*

### 2. Start the Frontend (React/Vite)
Navigate to the `client` directory, install the dependencies, and start the dev server:
```bash
cd client
npm install
npm run dev
```
*The frontend will run on `http://localhost:5173`. Open this in your browser to access the Healthcare Command Dashboard.*

---

## ⚠️ Disclaimer
**For Authorized Testing Only.** The NeuroFuzz AI fuzzing engine is designed to aggressively test application resilience. Only point the `Target REST API URL` at servers and systems you have explicit, legal permission to test. Doing otherwise may cause unintended denial-of-service (DoS) or data corruption on target systems.
