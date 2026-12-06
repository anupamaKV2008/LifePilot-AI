(() => {
  "use strict";
  const DEMO_PROMPT = "Draft an email to my team about a meeting tomorrow at 10 AM, plan a 30-minute calendar event, and draft a refund request for my cancelled order.";
  const STATUS_LABELS = { drafted: "Drafted", pending_approval: "Pending Approval", needs_information: "Needs Information", approved: "Approved (Not Executed)", rejected: "Rejected", failed: "Failed", executed: "Executed (Confirmed)" };
  let currentWorkflow = null, isSubmittingWorkflow = false;
  const pendingTaskIds = new Set();
  const simulationResults = new Map();
  const simulationActions = new Set(["send_email", "schedule_meeting", "create_reminder", "submit_refund_request"]);
  const $ = (id) => document.getElementById(id);

  const isLive = () => $("liveModeToggle").checked;
  const baseUrl = () => $("apiBaseUrl").value.trim().replace(/\/+$/, "");
  const showError = (msg) => { $("errorText").textContent = msg; $("errorBanner").classList.remove("hidden"); };
  const hideError = () => { $("errorText").textContent = ""; $("errorBanner").classList.add("hidden"); };

  function setLoading(on, msg = "") {
    isSubmittingWorkflow = on;
    $("submitRequestBtn").disabled = on;
    $("requestInput").disabled = on;
    $("loadingText").textContent = msg || "Chief of Staff is analyzing your request and delegating to specialist agents...";
    $("loadingBanner").classList.toggle("hidden", !on);
  }

  function updateModeUI() {
    $("modeBadge").textContent = isLive() ? "LIVE BACKEND MODE" : "MOCK DATA MODE";
    $("modeBadge").className = isLive() ? "badge badge-live" : "badge badge-mock";
    $("apiConfigPanel").classList.toggle("hidden", !isLive());
  }

  function formatOutput(out) {
    if (out == null) return "";
    if (typeof out === "string") return out;
    return typeof out === "object" ? Object.entries(out).map(([k, v]) => `${k}: ${typeof v === "object" ? JSON.stringify(v) : v}`).join("\n") : String(out);
  }

  function syncCounts(wf) {
    const tasks = Array.isArray(wf.tasks) ? wf.tasks : new Array();
    wf.total_tasks = tasks.length;
    wf.pending_approvals = tasks.filter((t) => t.status === "pending_approval").length;
    wf.approved_tasks = tasks.filter((t) => t.status === "approved").length;
    wf.rejected_tasks = tasks.filter((t) => t.status === "rejected").length;
    wf.executed_tasks = tasks.filter((t) => Boolean(t.executed) || t.status === "executed").length;
  }

  function mockWorkflow(message) {
    return {
      request_id: "wf_mock_" + Math.floor(100000 + Math.random() * 900000),
      message, intent: "multi_task_delegation", is_mock: true,
      summary: "Prepared 3 draft actions across Email, Calendar, and Refund specialists. Review and approve each draft individually.",
      tasks: [
        { task_id: "task_email_01", agent: "email", action: "draft_email", description: "Draft team announcement email for tomorrow's 10:00 AM meeting", parameters: { recipients: ["team@example.com"], subject: "Team Sync Tomorrow at 10:00 AM IST", timezone: "Asia/Kolkata" }, missing_fields: new Array(), requires_approval: true, status: "pending_approval", executed: false, output: "Subject: Team Sync Tomorrow at 10:00 AM IST\n\nHi Team,\n\nPlease note our upcoming team meeting tomorrow at 10:00 AM IST (30 minutes).\n\nBest regards,\n[Your Name]" },
        { task_id: "task_cal_02", agent: "calendar", action: "prepare_calendar_event", description: "Prepare 30-minute calendar invite for tomorrow at 10:00 AM IST", parameters: { title: "Team Sync Meeting", date: "Tomorrow", start_time: "10:00 AM", duration_minutes: 30, timezone: "Asia/Kolkata", attendees: ["team@example.com"] }, missing_fields: new Array(), requires_approval: true, status: "pending_approval", executed: false, output: "Event Preview: Team Sync Meeting\nWhen: Tomorrow, 10:00 AM - 10:30 AM (Asia/Kolkata)\nNote: Preview only — not booked until approved and executed." },
        { task_id: "task_refund_03", agent: "refund", action: "draft_refund_request", description: "Draft refund request message for cancelled order", parameters: { order_id: "ORD-DEMO-8841", reason: "Order cancelled prior to dispatch" }, missing_fields: ["merchant_support_email"], requires_approval: true, status: "pending_approval", executed: false, output: "Subject: Refund Request for Cancelled Order #ORD-DEMO-8841\n\nHello Support Team,\n\nPlease initiate a full refund for my cancelled order (#ORD-DEMO-8841).\n\nThank you,\n[Customer Name]" }
      ]
    };
  }

  async function createWorkflow(message) {
    if (!isLive()) {
      await new Promise((r) => setTimeout(r, 350));
      const wf = mockWorkflow(message);
      syncCounts(wf);
      return wf;
    }
    if (!baseUrl()) throw new Error("Please enter a valid Backend API Base URL.");
    const apiBase = baseUrl();
    const res = await fetch(`${apiBase}/api/workflows`, { method: "POST", headers: authHeaders(), body: JSON.stringify({ message }) });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || data.error || data.message || `Backend error (${res.status})`);
    data.is_mock = false;
    data.api_base = apiBase;
    return data;
  }

  async function reviewTask(wfId, taskId, decision, editedOutput) {
    if (currentWorkflow.is_mock) {
      await new Promise((r) => setTimeout(r, 200));
      const task = currentWorkflow.tasks.find((t) => t.task_id === taskId);
      if (!task) throw new Error("Task not found.");
      if (task.status !== "pending_approval" && task.status !== "drafted") throw new Error(`Task is already ${task.status}.`);
      if (editedOutput && editedOutput.trim()) task.output = editedOutput;
      task.status = decision === "approve" ? "approved" : "rejected";
      task.approval = task.status;
      task.approval_message = decision === "approve" ? "Approved by user (simulated). External execution has NOT occurred yet." : "Rejected by user (simulated). Action cancelled.";
      syncCounts(currentWorkflow);
      return currentWorkflow;
    }
    const res = await fetch(`${currentWorkflow.api_base}/api/workflows/${encodeURIComponent(wfId)}/tasks/${encodeURIComponent(taskId)}/review`, {
      method: "POST", headers: authHeaders(), body: JSON.stringify({ decision, edited_output: editedOutput })
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || data.error || data.message || `Review failed (${res.status})`);
    data.is_mock = false;
    data.api_base = currentWorkflow.api_base;
    return data;
  }

  function renderWorkflow(wf) {
    currentWorkflow = wf;
    syncCounts(wf);
    $("workflowSection").classList.remove("hidden");
    $("workflowIdText").textContent = wf.request_id || wf.id || "unknown-id";
    $("workflowSummaryTitle").textContent = wf.intent ? `Workflow Plan (${String(wf.intent).replace(/_/g, " ")})` : "Workflow Plan";
    $("workflowSummaryText").textContent = wf.summary || "Review each proposed draft below.";
    $("dataSourceTag").textContent = wf.is_mock ? "Simulated / Mock Response" : "Live Backend API Response";
    $("dataSourceTag").className = wf.is_mock ? "badge badge-mock" : "badge badge-live";
    $("statTotal").textContent = String(wf.total_tasks ?? 0);
    $("statPending").textContent = String(wf.pending_approvals ?? 0);
    $("statApproved").textContent = String(wf.approved_tasks ?? 0);
    $("statRejected").textContent = String(wf.rejected_tasks ?? 0);
    $("statExecuted").textContent = String(wf.executed_tasks ?? 0);

    const container = $("agentGroupsContainer");
    container.replaceChildren();
    const tasks = Array.isArray(wf.tasks) ? wf.tasks : new Array();
    const groups = new Map();
    tasks.forEach((t) => {
      const key = (t.agent || "general").toLowerCase();
      if (!groups.has(key)) groups.set(key, new Array());
      groups.get(key).push(t);
    });

    groups.forEach((agentTasks, agentName) => {
      const sec = document.createElement("section");
      sec.className = "agent-group";
      const h3 = document.createElement("h3");
      h3.className = "agent-group-title";
      h3.textContent = `${agentName} Specialist Agent (${agentTasks.length})`;
      sec.appendChild(h3);
      const grid = document.createElement("div");
      grid.className = "task-grid";
      agentTasks.forEach((t) => grid.appendChild(buildCard(wf, t)));
      sec.appendChild(grid);
      container.appendChild(sec);
    });
  }

  function buildCard(wf, task) {
    const card = document.createElement("article");
    card.className = "task-card";
    const statusKey = task.executed ? "executed" : (task.status || "drafted");
    const reviewable = task.status === "pending_approval";
    const header = document.createElement("div");
    header.className = "task-card-header";
    const title = document.createElement("h4");
    title.className = "task-title";
    title.textContent = task.description || task.action || "Proposed Task";
    const badge = document.createElement("span");
    badge.className = `badge status-${statusKey}`;
    badge.textContent = STATUS_LABELS[statusKey] || statusKey;
    header.append(title, badge);
    card.appendChild(header);

    if (task.parameters && Object.keys(task.parameters).length) {
      const box = document.createElement("div");
      box.className = "task-params";
      const ul = document.createElement("ul");
      Object.entries(task.parameters).forEach(([k, v]) => {
        const li = document.createElement("li");
        const b = document.createElement("strong");
        b.textContent = `${k}: `;
        const s = document.createElement("span");
        s.textContent = Array.isArray(v) ? v.join(", ") : String(v);
        li.append(b, s);
        ul.appendChild(li);
      });
      box.appendChild(ul);
      card.appendChild(box);
    }

    if (Array.isArray(task.missing_fields) && task.missing_fields.length) {
      const miss = document.createElement("div");
      miss.className = "missing-alert";
      miss.textContent = `Missing information: ${task.missing_fields.join(", ")}`;
      card.appendChild(miss);
    }

    const editor = document.createElement("textarea");
    editor.className = "draft-editor";
    editor.value = formatOutput(task.output);
    editor.readOnly = !reviewable || !wf.is_mock;
    card.appendChild(editor);

    if (task.approval_message || task.status === "approved") {
      const note = document.createElement("p");
      note.className = "approval-note";
      note.textContent = (!wf.is_mock && task.status === "approved") ? "Task approved. No real external execution is enabled in this demo." : task.approval_message || "Approved by user. Not yet sent, booked, or submitted until confirmed.";
      card.appendChild(note);
    }

    if (reviewable) {
      const actions = document.createElement("div");
      actions.className = "task-actions";
      const appBtn = document.createElement("button");
      appBtn.type = "button";
      appBtn.className = "btn btn-approve";
      appBtn.textContent = "Approve Draft";
      const rejBtn = document.createElement("button");
      rejBtn.type = "button";
      rejBtn.className = "btn btn-reject";
      rejBtn.textContent = "Reject";
      appBtn.disabled = rejBtn.disabled = pendingTaskIds.has(task.task_id);

      const decide = async (decision) => {
        if (isSubmittingWorkflow || pendingTaskIds.size) return;
        hideError();
        pendingTaskIds.add(task.task_id);
        appBtn.disabled = rejBtn.disabled = true;
        try {
          renderWorkflow(await reviewTask(wf.request_id || wf.id, task.task_id, decision, editor.value));
        } catch (err) {
          showError(err.message || "Could not submit decision.");
        } finally {
          pendingTaskIds.delete(task.task_id);
          if (currentWorkflow) renderWorkflow(currentWorkflow);
        }
      };
      appBtn.onclick = () => decide("approve");
      rejBtn.onclick = () => decide("reject");
      actions.append(appBtn, rejBtn);
      card.appendChild(actions);
    }
    const wfId = wf.request_id || wf.id;
    const resultKey = JSON.stringify([wf.api_base, wfId, task.task_id]);
    const result = simulationResults.get(resultKey);
    if (result) {
      const note = document.createElement("p");
      note.className = "approval-note";
      note.textContent = `${result.message || "Simulation recorded."} Reference: ${result.reference_id || "Unavailable"}. No real external action occurred.`;
      card.appendChild(note);
    }
    if (!wf.is_mock && wf.api_base && task.status === "approved" &&
        task.requires_approval === true && !task.executed &&
        Array.isArray(task.missing_fields) && !task.missing_fields.length &&
        simulationActions.has(task.action)) {
      const actions = document.createElement("div");
      actions.className = "task-actions";
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-primary";
      btn.textContent = result ? "Simulation Recorded" : "Simulate Execution";
      btn.disabled = Boolean(result) || pendingTaskIds.has(task.task_id);
      btn.onclick = async () => {
        if (isSubmittingWorkflow || pendingTaskIds.size || simulationResults.has(resultKey)) return;
        pendingTaskIds.add(task.task_id);
        btn.disabled = true;
        hideError();
        try {
          const res = await fetch(`${wf.api_base}/api/workflows/${encodeURIComponent(wfId)}/tasks/${encodeURIComponent(task.task_id)}/execute`, { method: "POST", headers: authHeaders() });
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Simulation failed (${res.status})`);
          if (data.simulated !== true || data.executed !== false || !["simulated", "duplicate"].includes(data.status)) throw new Error("Unexpected simulation response.");
          simulationResults.set(resultKey, data);
        } catch (err) {
          showError(err.message || "Simulation failed.");
        } finally {
          pendingTaskIds.delete(task.task_id);
          if (currentWorkflow && (currentWorkflow.request_id || currentWorkflow.id) === wfId) renderWorkflow(currentWorkflow);
        }
      };
      actions.appendChild(btn);
      card.appendChild(actions);
    }
    return card;
  }

  $("liveModeToggle").onchange = () => { hideError(); updateModeUI(); };
  $("fillDemoBtn").onclick = () => { $("requestInput").value = DEMO_PROMPT; $("requestInput").focus(); };
  $("dismissErrorBtn").onclick = hideError;
  $("healthCheckBtn").onclick = async () => {
    if (!baseUrl()) { $("healthStatus").textContent = "Enter a Backend API URL first."; return; }
    $("healthStatus").textContent = "Checking...";
    try {
      const res = await fetch(`${baseUrl()}/api/health`);
      const json = await res.json().catch(() => ({}));
      $("healthStatus").textContent = res.ok ? `Connected! Status: ${json.status || "ok"}` : `Error: HTTP ${res.status}`;
    } catch (e) {
      $("healthStatus").textContent = `Offline (${e.message}). Keep Mock Mode on until the FastAPI backend is running.`;
    }
  };
  $("workflowForm").onsubmit = async (e) => {
    e.preventDefault();
    if (isSubmittingWorkflow || pendingTaskIds.size) return;
    const msg = $("requestInput").value.trim();
    if (!msg) return showError("Please enter a task request.");
    hideError();
    setLoading(true);
    try { renderWorkflow(await createWorkflow(msg)); }
    catch (err) { showError(err.message || "Failed to generate workflow."); }
    finally { setLoading(false); }
  };

  let accessToken = "";

  function authHeaders() {
    if (!accessToken) {
      throw new Error("Please login first.");
    }
    return {
      "Authorization": `Bearer ${accessToken}`,
      "Content-Type": "application/json"
    };
  }

  async function accountRequest(path, options = {}) {
    const response = await fetch(path, options);
    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : `Request failed (${response.status})`
      );
    }

    return data;
  }

  $("registerBtn").onclick = async () => {
    try {
      await accountRequest("/task-manager/auth/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          name: $("authName").value.trim(),
          email: $("authEmail").value.trim(),
          password: $("authPassword").value
        })
      });

      $("authStatus").textContent =
        "Registration successful. You can now login.";
    } catch (error) {
      $("authStatus").textContent = error.message;
    }
  };

  $("loginBtn").onclick = async () => {
    try {
      const form = new URLSearchParams({
        username: $("authEmail").value.trim(),
        password: $("authPassword").value
      });

      const data = await accountRequest(
        "/task-manager/auth/login",
        {method: "POST", body: form}
      );

      accessToken = data.access_token;

      $("authStatus").textContent =
        `Logged in as ${data.user.name}`;

      $("authPassword").value = "";
      $("authFields").classList.add("hidden");
      $("accountActions").classList.remove("hidden");
      $("liveModeToggle").checked = true;
      $("apiBaseUrl").value = window.location.origin;

      updateModeUI();

    } catch (error) {
      $("authStatus").textContent = error.message;
    }
  };

  $("logoutBtn").onclick = () => {
    if (isSubmittingWorkflow || pendingTaskIds.size) return;

    accessToken = "";
    currentWorkflow = null;
    simulationResults.clear();

    $("historyList").replaceChildren();
    $("agentGroupsContainer").replaceChildren();
    $("workflowSection").classList.add("hidden");
    $("accountActions").classList.add("hidden");
    $("authFields").classList.remove("hidden");
    $("authStatus").textContent = "Logged out.";
    $("requestInput").value = "";
    $("liveModeToggle").checked = false;

    hideError();
    updateModeUI();
  };

  $("historyBtn").onclick = async () => {
    if (isSubmittingWorkflow || pendingTaskIds.size) return;

    try {
      const workflows = await accountRequest(
        "/api/workflows",
        {headers: authHeaders()}
      );

      const list = $("historyList");
      list.replaceChildren();

      if (!workflows.length) {
        list.textContent = "No saved workflows yet.";
        return;
      }

      workflows.forEach((workflow) => {
        const button = document.createElement("button");

        button.className = "btn btn-secondary";
        button.style.margin = "6px";
        button.textContent = workflow.message;

        button.onclick = () => {
          if (isSubmittingWorkflow || pendingTaskIds.size) return;

          workflow.is_mock = false;
          workflow.api_base = window.location.origin;
          renderWorkflow(workflow);
        };

        list.appendChild(button);
      });

    } catch (error) {
      showError(error.message);
    }
  };

  $("apiBaseUrl").value = window.location.origin;
  $("apiBaseUrl").readOnly = true;


  updateModeUI();
})();
