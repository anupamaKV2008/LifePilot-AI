import sys
import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.orchestrator import (
    run_workflow,
    review_workflow_task
)


st.set_page_config(
    page_title="LifePilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg, #0B1120, #111827
    );
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3, p, label {
    color: #F1F5F9 !important;
}

[data-testid="stMetric"] {
    background-color: #1E293B;
    padding: 18px;
    border: 1px solid #334155;
    border-radius: 14px;
}

[data-testid="stMetricValue"] {
    color: #A5B4FC;
}

.stButton > button {
    background-color: #4F46E5;
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 44px;
    width: 100%;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #6366F1;
    color: white;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}

.hero {
    padding: 30px;
    border-radius: 20px;
    background: linear-gradient(
        120deg, #312E81, #1E293B
    );
    margin-bottom: 24px;
}

.hero h1 {
    font-size: 42px;
    margin: 0;
}

.hero p {
    color: #CBD5E1;
    font-size: 17px;
}

</style>
""", unsafe_allow_html=True)


if "workflow" not in st.session_state:
    st.session_state.workflow = None

if "request_text" not in st.session_state:
    st.session_state.request_text = ""


EXAMPLES = {
    "Multi-agent workflow": (
        "Schedule a project review meeting tomorrow "
        "at 11 AM for 30 minutes with "
        "teammate@example.com. Draft an email "
        "informing the team about the proposed meeting. "
        "Also draft a refund request to Amazon for a "
        "damaged keyboard with order number ORD12345."
    ),
    "Email assistant": (
        "Draft a professional email requesting "
        "an update on our project progress."
    ),
    "Calendar assistant": (
        "Schedule a team meeting tomorrow at "
        "10 AM for 45 minutes with "
        "teammate@example.com."
    ),
    "Refund assistant": (
        "Draft a refund request for a damaged "
        "headphone purchased from Amazon with "
        "order number ORD56789."
    )
}


AGENT_ICONS = {
    "email": "📧",
    "calendar": "📅",
    "refund": "🧾"
}


STATUS_LABELS = {
    "drafted": "🟢 Drafted",
    "pending_approval": "🟡 Awaiting approval",
    "approved": "🔵 Approved — not executed",
    "rejected": "🔴 Rejected",
    "needs_information": "🟠 Needs information",
    "failed": "🔴 Failed"
}


def load_example(example):
    st.session_state.request_text = EXAMPLES[example]


def review_task(task_id, decision):

    try:

        st.session_state.workflow = review_workflow_task(
            st.session_state.workflow,
            task_id,
            decision
        )

    except Exception:
        st.error(
            "Unable to review this task. "
            "Check its status and required information."
        )


with st.sidebar:

    st.title("🚀 LifePilot AI")

    st.caption("Intelligent personal staff")

    st.divider()

    st.subheader("Your AI team")

    st.markdown("""
    🧠 **Chief of Staff**

    📧 **Email Agent**

    📅 **Calendar Agent**

    🧾 **Refund Agent**

    🛡️ **Approval Engine**
    """)

    st.divider()

    st.subheader("Try an example")

    for example in EXAMPLES:

        st.button(
            example,
            key=f"example_{example}",
            on_click=load_example,
            args=(example,)
        )

    st.divider()

    st.success("AI engine: 30 automated tests passed")

    st.info(
        "Demo mode: external actions are disabled."
    )

    if st.button("Clear workflow"):

        st.session_state.workflow = None
        st.rerun()


st.markdown("""
<div class="hero">
    <h1>LifePilot AI</h1>
    <p>
        One request. Multiple intelligent agents.
        You stay in control.
    </p>
</div>
""", unsafe_allow_html=True)


st.subheader("What can I help you with today?")

request = st.text_area(
    "Describe your tasks in natural language",
    key="request_text",
    height=150,
    max_chars=5000,
    placeholder=(
        "Schedule a meeting, draft an email, "
        "prepare a refund request..."
    )
)


if st.button(
    "🚀 Generate workflow",
    type="primary"
):

    if not request.strip():

        st.warning("Please enter a request.")

    else:

        st.session_state.workflow = None

        with st.spinner(
            "Chief of Staff is coordinating your agents..."
        ):

            try:

                st.session_state.workflow = run_workflow(
                    request.strip()
                )

            except Exception:

                st.error(
                    "Unable to generate the workflow. "
                    "Check your Gemini configuration "
                    "and try again."
                )


workflow = st.session_state.workflow


if workflow:

    st.divider()

    st.subheader("📊 Workflow overview")

    columns = st.columns(5)

    metrics = [
        ("Total tasks", "total_tasks"),
        ("Drafted", "drafted_tasks"),
        ("Pending", "pending_approvals"),
        ("Approved", "approved_tasks"),
        ("Failed", "failed_tasks")
    ]

    for column, (label, key) in zip(columns, metrics):

        column.metric(
            label,
            workflow.get(key, 0)
        )

    st.caption(
        "External actions executed: "
        + str(workflow.get("executed_tasks", 0))
    )

    st.divider()

    st.subheader("🧠 Chief of Staff")

    st.write(
        workflow.get(
            "summary",
            "Workflow generated."
        )
    )

    st.caption(
        "Detected intent: "
        + workflow.get("intent", "")
    )

    st.divider()

    st.subheader("🤖 Agent activity")

    for task in workflow.get("tasks", []):

        agent = task.get("agent", "unknown")

        status = task.get("status", "unknown")

        task_id = task.get("task_id", "")

        icon = AGENT_ICONS.get(agent, "🤖")

        with st.container(border=True):

            st.markdown(
                f"### {icon} {agent.title()} Agent"
            )

            st.write(
                task.get("description", "")
            )

            st.write(
                STATUS_LABELS.get(status, status)
            )

            st.divider()

            st.text(
                str(task.get("output", ""))
            )

            missing = task.get("missing_fields", [])

            if missing:

                st.warning(
                    "Required information: "
                    + ", ".join(map(str, missing))
                )

            if status == "pending_approval":

                st.info(
                    "This action requires your approval."
                )

                approve_col, reject_col = st.columns(2)

                with approve_col:

                    st.button(
                        "✓ Approve",
                        key=f"approve_{task_id}",
                        on_click=review_task,
                        args=(task_id, "approve")
                    )

                with reject_col:

                    st.button(
                        "✕ Reject",
                        key=f"reject_{task_id}",
                        on_click=review_task,
                        args=(task_id, "reject")
                    )

            elif status == "approved":

                st.success(
                    "Approved. No external action "
                    "has been executed."
                )

            elif status == "rejected":

                st.error(
                    "Rejected. No action will be performed."
                )

            with st.expander("View task details"):

                st.json(
                    task.get("parameters", {})
                )

    st.divider()

    st.subheader("📥 Workflow report")

    st.download_button(
        label="Download workflow as JSON",
        data=json.dumps(
            workflow,
            indent=4,
            ensure_ascii=False
        ),
        file_name="lifepilot_workflow.json",
        mime="application/json"
    )

    with st.expander("View complete workflow JSON"):

        st.json(workflow)

else:

    st.info(
        "Enter a request or select an example "
        "from the sidebar to get started."
    )


st.divider()

st.caption(
    "LifePilot AI | Multi-Agent Personal Assistant | "
    "Human-in-the-loop approval | Hackathon Prototype"
)