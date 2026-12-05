# LifePilot AI — Frontend Dashboard (Member 3)

Responsive browser dashboard for **LifePilot AI** that lets users submit natural-language requests, inspect drafts grouped by specialist agent (`email`, `calendar`, `refund`), edit draft text before approval, and approve or reject individual tasks.

## Safety & Design Guarantees
- **Explicit Status Separation:** Clearly distinguishes `drafted` / `pending_approval`, `approved` (not yet executed), `rejected`, `needs_information`, `failed`, and `executed`.
- **No False Execution Claims:** Approving a draft never labels the task as sent, booked, or refunded unless confirmed by a backend execution response (`executed: true`).
- **XSS Protection:** All AI-generated and user-supplied strings are rendered strictly via `textContent` / `.value` (never raw `innerHTML`).
- **Duplicate-Click Prevention:** Submit and Approve/Reject buttons disable immediately while requests are in flight.
- **Zero Secrets in Browser:** No Gemini API keys or provider tokens exist anywhere in `frontend/`.

## How to Run Locally

### Option 1: Python Built-in HTTP Server (Recommended)
From the project root (`LifePilot-AI`), run:

```powershell
python -m http.server 8080 --directory frontend
```

Then open **http://127.0.0.1:8080** in your browser.

### Option 2: Direct File Open
Double-click `frontend/index.html` to open it directly in Chrome, Edge, or Firefox.

## Modes
1. **Mock Data Mode (Default):** Runs completely standalone with clearly labeled simulated responses matching `AI_ENGINE_GUIDE.md`. Click **Load Example Prompt** -> **Plan & Draft Tasks** to test approving and rejecting tasks.
2. **Live Backend API Mode:** Toggle **Use Live Backend API** in the top bar and configure the Flask URL (default `http://127.0.0.1:5000`).

## Expected Backend API Contract (For Member 2 Integration)
- `GET /api/health` -> `{"status": "ok"}`
- `POST /api/workflows` with `{"message": "..."}` -> returns workflow JSON matching `agents.orchestrator.run_workflow(message)` (`request_id`, `summary`, `tasks`, `total_tasks`, `pending_approvals`, `approved_tasks`, `rejected_tasks`, `executed_tasks`).
- `POST /api/workflows/<workflow_id>/tasks/<task_id>/review` with `{"decision": "approve" | "reject", "edited_output": "..."}` -> persists decision server-side and returns updated workflow JSON.
