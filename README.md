# LifePilot AI

### Your Personal AI Chief of Staff

**Homingo Hack Days 2026 | A3 — Personal Staff for Everyone**

LifePilot AI is an agentic, multi-agent personal productivity assistant that transforms natural-language requests into structured workflows, delegates responsibilities to specialist AI agents, and enables users to review, approve and simulate proposed actions through a unified dashboard.

## Problem Statement

Managing emails, meetings, reminders, refund requests and everyday responsibilities across multiple applications creates unnecessary administrative workload.

LifePilot AI addresses this problem by providing a centralized AI-powered personal staff system that coordinates multiple specialist agents while maintaining human control over important decisions.

## Our Solution

Instead of interacting with multiple applications independently, users can describe their requirements in a single natural-language request.

The Chief of Staff agent interprets the request, creates a structured plan and delegates tasks to the appropriate specialist agents.

Users can review the generated outputs, approve or reject eligible actions, simulate execution and revisit saved workflows.

## Key Features

- Natural-language task processing using Google Gemini.
- Intelligent multi-agent orchestration.
- Email drafting and simulated sending.
- Calendar event planning and simulated scheduling.
- Reminder preparation.
- Refund request drafting and simulated submission.
- Human-in-the-loop approval and rejection.
- User registration and authentication.
- JWT-based access control.
- Secure password hashing using Argon2.
- SQLite-based persistent workflow storage.
- User-specific workflow history.
- Persistent duplicate simulation prevention.
- Responsive web dashboard.
- Mock and live backend modes.
- Input validation and AI response recovery.
- Standalone Streamlit demonstration.

## System Architecture

```text
User
  |
Web Dashboard
  |
FastAPI Backend
  |
Authentication and Authorization
  |
Chief of Staff Agent
  |
Multi-Agent Orchestrator
  |
  +-- Email Agent
  +-- Calendar Agent
  +-- Refund Agent
  |
Human Approval
  |
Simulation Execution Manager
  |
Duplicate Prevention Registry
  |
SQLite Database
```

## Specialist Agents

| Agent | Responsibility |
|---|---|
| Chief of Staff | Understand requests and delegate tasks |
| Email Agent | Prepare professional email drafts |
| Calendar Agent | Prepare meetings and reminders |
| Refund Agent | Prepare refund request drafts |
| Approval Engine | Validate user approval and rejection |
| Execution Manager | Route approved actions to simulation adapters |

## Technology Stack

| Layer | Technology |
|---|---|
| Programming Language | Python |
| Artificial Intelligence | Google Gemini |
| AI SDK | Google GenAI |
| Backend | FastAPI |
| API Server | Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Authentication | JWT, PyJWT |
| Password Security | Argon2, pwdlib |
| Data Validation | Pydantic |
| Configuration | python-dotenv |
| Automated Testing | pytest |
| Backup Demonstration | Streamlit |
| Version Control | Git and GitHub |

## Project Structure

```text
LifePilot-AI/
|-- agents/
|-- backened/
|-- frontend/
|-- integrations/
|-- tests/
|-- demo/
|-- integration_api.py
|-- requirements.txt
|-- AI_ENGINE_GUIDE.md
|-- .env.example
|-- .gitignore
|-- README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/anupamaKV2008/LifePilot-AI.git
cd LifePilot-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
python -m pip install -r backened/requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` into a new file named `.env`.

Provide a valid Gemini API key and generate a private JWT secret using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Set the generated value as `JWT_SECRET_KEY` in `.env`.

Never commit or publicly share the `.env` file.

### 5. Start the application

```bash
python -m uvicorn integration_api:app --host 127.0.0.1 --port 8000
```

Open:

http://127.0.0.1:8000

Register an account, log in and begin generating workflows.

## Example Request

Schedule a 30-minute meeting titled Project Review tomorrow at 11 AM IST with teammate@example.com. Draft an email announcing the meeting and prepare a refund request for a damaged keyboard, order number ORD12345.

The system will generate specialist tasks, display their proposed outputs and identify actions requiring approval.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/health | Backend health check |
| POST | /task-manager/auth/register | User registration |
| POST | /task-manager/auth/login | User login |
| GET | /task-manager/auth/me | Current user |
| POST | /api/workflows | Generate workflow |
| GET | /api/workflows | Retrieve saved workflows |
| GET | /api/workflows/{workflow_id} | Retrieve individual workflow |
| POST | /api/workflows/{workflow_id}/tasks/{task_id}/review | Approve or reject task |
| POST | /api/workflows/{workflow_id}/tasks/{task_id}/execute | Simulate approved action |

## Testing

Run the automated test suite:

```bash
python -m pytest tests -q
```

Final recorded result:

```text
72 passed in 3.09s
```

The automated suite covers agent behavior, validation, reliability, simulation adapters and duplicate prevention.

The team also completed manual testing of registration, login, workflow generation, approval, rejection, simulation and saved workflow history.

## Safety and Human Control

LifePilot AI separates planning, approval and execution.

- Eligible actions require explicit user approval.
- Workflow endpoints require authentication.
- Saved workflows are associated with individual users.
- Missing information is identified before execution.
- Duplicate simulations are prevented through a persistent registry.
- API keys and authentication secrets are stored outside version control.
- Simulated actions are distinguished from real external execution.

## Team Contributions

| Member | Contribution |
|---|---|
| Member 1 | AI engine, Gemini integration, specialist agents, orchestration, approval engine and final system integration |
| Member 2 | Backend APIs, SQLite database, authentication and task management |
| Member 3 | Responsive frontend dashboard and workflow visualization |
| Member 4 | Integration adapters, simulation execution manager, duplicate prevention, automated testing and final submission |

## Current Limitations

LifePilot AI is a functional hackathon prototype, not a production-ready personal assistant.

Email delivery, calendar bookings and refund submissions are simulated. No actual external transactions are performed.

Live AI generation requires a valid Gemini API key and access to the configured model.

Production deployment would require additional security testing, rate limiting, provider integrations and operational monitoring.

## Future Scope

- Real Gmail and Google Calendar integrations.
- Additional specialist agents.
- Personalized scheduling and recommendations.
- Proactive reminders.
- Improved workflow recovery and execution history.
- Mobile application support.
- Production-grade cloud deployment.

## Project Vision

LifePilot AI aims to make intelligent personal assistance accessible to everyone through a coordinated team of AI agents that reduces everyday administrative workload while keeping users in control.

**Plan. Delegate. Approve. Simplify.**

Developed for Homingo Hack Days 2026.