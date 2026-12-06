
// ============================================
// LIFEPILOT AI - COMPLETE FRONTEND
// ============================================

// BACKEND CONNECTION
const API_URL = "http://127.0.0.1:8000";

// SESSION STORAGE
const tokenKey = "lifepilot_token";
const emailKey = "lifepilot_email";

// ============================================
// GET HTML ELEMENTS
// ============================================

const authSection = document.getElementById("authSection");
const dashboard = document.getElementById("dashboard");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");

const showLogin = document.getElementById("showLogin");
const showRegister = document.getElementById("showRegister");

const authMessage = document.getElementById("authMessage");

const taskForm = document.getElementById("taskForm");
const taskList = document.getElementById("taskList");
const message = document.getElementById("message");

const logoutButton = document.getElementById("logoutButton");

// Check required HTML elements
if (
    !authSection ||
    !dashboard ||
    !loginForm ||
    !registerForm ||
    !taskForm ||
    !taskList
) {
    console.error(
        "LifePilot AI: Required HTML elements are missing."
    );
}

// ============================================
// DASHBOARD STYLES
// ============================================

const dashboardStyles = document.createElement("style");

dashboardStyles.textContent = `
.task-card {
    padding: 20px;
    margin: 15px 0;
    border-radius: 12px;
    background: white;
    box-shadow: 0 3px 12px rgba(0,0,0,0.08);
}

.priority-badge {
    display: inline-block;
    padding: 7px 14px;
    margin: 5px 0;
    border-radius: 7px;
    font-weight: bold;
}

.high-priority {
    color: #b91c1c;
    background: #fee2e2;
}

.medium-priority {
    color: #92400e;
    background: #fef3c7;
}

.low-priority {
    color: #166534;
    background: #dcfce7;
}

.task-steps {
    padding: 12px;
    margin-top: 10px;
    background: #f3f4f6;
    border-radius: 8px;
}

.task-steps p {
    margin: 7px 0;
}

.dashboard-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-bottom: 20px;
}

.stat-card {
    padding: 15px;
    border-radius: 10px;
    background: #f3f4f6;
    text-align: center;
}

.stat-card h2 {
    margin: 5px;
}

.task-action-button {
    padding: 10px 15px;
    margin: 8px 8px 0 0;
    border: none;
    border-radius: 7px;
    background: #4338ca;
    color: white;
    cursor: pointer;
}

.task-action-button:disabled {
    background: #15803d;
    cursor: not-allowed;
}

@media(max-width: 550px) {
    .dashboard-stats {
        grid-template-columns: 1fr;
    }
}
`;

document.head.appendChild(dashboardStyles);

// ============================================
// SESSION FUNCTIONS
// ============================================

function getToken() {
    return sessionStorage.getItem(tokenKey);
}

function showAuth() {
    sessionStorage.removeItem(tokenKey);
    sessionStorage.removeItem(emailKey);

    dashboard.hidden = true;
    authSection.hidden = false;

    loginForm.hidden = false;
    registerForm.hidden = true;

    taskList.replaceChildren();
}

function showDashboard() {
    authSection.hidden = true;
    dashboard.hidden = false;

    const userEmail = document.getElementById("userEmail");

    if (userEmail) {
        userEmail.textContent =
            sessionStorage.getItem(emailKey) || "";
    }

    loadTasks();
}

// ============================================
// API REQUEST FUNCTION
// ============================================

async function apiRequest(url, options = {}) {
    const headers = {
        ...options.headers
    };

    if (getToken()) {
        headers.Authorization = `Bearer ${getToken()}`;
    }

    const response = await fetch(API_URL + url, {
        ...options,
        headers
    });

    if (response.status === 401) {
        showAuth();
        throw new Error(
            "Session expired. Please log in again."
        );
    }

    return response;
}

// ============================================
// SWITCH LOGIN AND REGISTER
// ============================================

if (showLogin) {
    showLogin.addEventListener("click", () => {
        loginForm.hidden = false;
        registerForm.hidden = true;
        authMessage.textContent = "";
    });
}

if (showRegister) {
    showRegister.addEventListener("click", () => {
        registerForm.hidden = false;
        loginForm.hidden = true;
        authMessage.textContent = "";
    });
}

// ============================================
// USER REGISTRATION
// ============================================

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const user = {
        name: document.getElementById("registerName").value.trim(),
        email: document.getElementById("registerEmail").value.trim(),
        password: document.getElementById("registerPassword").value
    };

    try {
        authMessage.textContent = "Creating your account...";

        const response = await fetch(
            API_URL + "/auth/register",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(user)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Registration failed."
            );
        }

        authMessage.textContent =
            "Account created successfully! Please login.";

        registerForm.reset();

        loginForm.hidden = false;
        registerForm.hidden = true;

        document.getElementById("loginEmail").value =
            user.email;

    } catch (error) {
        authMessage.textContent = error.message;
        console.error("Registration error:", error);
    }
});

// ============================================
// USER LOGIN
// ============================================

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email =
        document.getElementById("loginEmail").value.trim();

    const password =
        document.getElementById("loginPassword").value;

    try {
        authMessage.textContent = "Logging in...";

        const formData = new URLSearchParams();

        formData.append("username", email);
        formData.append("password", password);
        formData.append("grant_type", "password");

        const response = await fetch(
            API_URL + "/auth/login",
            {
                method: "POST",
                headers: {
                    "Content-Type":
                        "application/x-www-form-urlencoded"
                },
                body: formData.toString()
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Login failed."
            );
        }

        if (!result.access_token) {
            throw new Error(
                "Authentication token not received."
            );
        }

        sessionStorage.setItem(
            tokenKey,
            result.access_token
        );

        sessionStorage.setItem(emailKey, email);

        loginForm.reset();
        authMessage.textContent = "";

        showDashboard();

    } catch (error) {
        authMessage.textContent = error.message;
        console.error("Login error:", error);
    }
});

// ============================================
// DASHBOARD STATISTICS
// ============================================

function displayStatistics(tasks) {
    let stats = document.getElementById("dashboardStats");

    if (!stats) {
        stats = document.createElement("div");
        stats.id = "dashboardStats";

        taskList.parentElement.insertBefore(
            stats,
            taskList
        );
    }

    const total = tasks.length;

    const completed = tasks.filter(
        task => task.status === "Completed"
    ).length;

    const highPriority = tasks.filter(
        task => task.priority === "High"
    ).length;

    stats.className = "dashboard-stats";
    stats.replaceChildren();

    const values = [
        { label: "Total Tasks", value: total },
        { label: "Completed", value: completed },
        { label: "High Priority", value: highPriority }
    ];

    values.forEach(item => {
        const card = document.createElement("div");
        card.className = "stat-card";

        const number = document.createElement("h2");
        number.textContent = item.value;

        const label = document.createElement("p");
        label.textContent = item.label;

        card.append(number, label);
        stats.appendChild(card);
    });
}

// ============================================
// LOAD USER TASKS
// ============================================

async function loadTasks() {
    try {
        taskList.textContent = "Loading tasks...";

        const response = await apiRequest("/tasks");

        if (!response.ok) {
            throw new Error("Unable to load tasks.");
        }

        const tasks = await response.json();

        if (!Array.isArray(tasks)) {
            throw new Error("Invalid task data received.");
        }

        // SORT TASKS BY PRIORITY
        const priorityOrder = {
            High: 1,
            Medium: 2,
            Low: 3
        };

        tasks.sort((a, b) => {
            return (
                (priorityOrder[a.priority] || 4) -
                (priorityOrder[b.priority] || 4)
            );
        });

        // UPDATE STATISTICS
        displayStatistics(tasks);

        taskList.replaceChildren();

        if (tasks.length === 0) {
            taskList.textContent =
                "No tasks available. Add your first task!";
            return;
        }

        tasks.forEach(task => {
            const card = document.createElement("div");
            card.className = "task-card";

            // TASK TITLE
            const title = document.createElement("h3");
            title.textContent = task.title;

            // DESCRIPTION
            const description = document.createElement("p");
            description.textContent =
                task.description || "No description";

            // DUE DATE
            const dueDate = document.createElement("p");
            dueDate.textContent =
                "Due date: " + (task.due_date || "Not set");

            // STATUS
            const status = document.createElement("p");
            status.textContent = "Status: " + task.status;

            // PRIORITY
            const priorityValue = [
                "High",
                "Medium",
                "Low"
            ].includes(task.priority)
                ? task.priority
                : "Low";

            const priority = document.createElement("span");

            priority.textContent =
                "Priority: " + priorityValue;

            priority.className = "priority-badge";

            priority.classList.add(
                priorityValue.toLowerCase() + "-priority"
            );

            // AI SUGGESTION
            const suggestion = document.createElement("p");

            suggestion.textContent =
                "AI Suggestion: " +
                (task.suggestion ||
                    "Plan your task carefully.");

            // AI SUGGESTED STEPS
            const steps = document.createElement("div");
            steps.className = "task-steps";

            const stepsTitle = document.createElement("h4");
            stepsTitle.textContent = "AI Suggested Steps";

            steps.appendChild(stepsTitle);

            (task.suggested_steps || []).forEach(step => {
                const item = document.createElement("p");
                item.textContent = "✓ " + step;
                steps.appendChild(item);
            });

            // MARK AS COMPLETED BUTTON
            const completeButton =
                document.createElement("button");

            completeButton.className =
                "task-action-button";

            completeButton.textContent =
                task.status === "Completed"
                    ? "Completed ✓"
                    : "Mark as Completed";

            completeButton.disabled =
                task.status === "Completed";

            completeButton.addEventListener("click", () => {
                completeTask(task.id);
            });

            // DELETE BUTTON
            const deleteButton =
                document.createElement("button");

            deleteButton.className =
                "task-action-button";

            deleteButton.textContent = "Delete Task";

            deleteButton.addEventListener("click", () => {
                deleteTask(task.id);
            });

            // ADD ELEMENTS TO TASK CARD
            card.append(
                title,
                description,
                dueDate,
                status,
                priority,
                suggestion,
                steps,
                completeButton,
                deleteButton
            );

            taskList.appendChild(card);
        });

    } catch (error) {
        taskList.textContent = error.message;
        console.error("Task loading error:", error);
    }
}

// ============================================
// ADD TASK
// ============================================

taskForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const task = {
        title: document.getElementById("title").value.trim(),

        description:
            document.getElementById("description").value.trim(),

        due_date:
            document.getElementById("due_date").value
    };

    if (!task.title) {
        message.textContent =
            "Please enter a task title.";
        return;
    }

    try {
        message.textContent =
            "Analyzing and adding your task...";

        const response = await apiRequest(
            "/tasks",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(task)
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not add task."
            );
        }

        message.textContent =
            "Task added successfully! AI priority: " +
            (result.ai_analysis?.priority || "Assigned");

        taskForm.reset();

        await loadTasks();

    } catch (error) {
        message.textContent = error.message;
        console.error("Add task error:", error);
    }
});

// ============================================
// MARK TASK AS COMPLETED
// ============================================

async function completeTask(taskId) {
    try {
        message.textContent = "Updating task...";

        const response = await apiRequest(
            `/tasks/${taskId}/complete`,
            {
                method: "PUT"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail ||
                "Could not complete task."
            );
        }

        message.textContent =
            "Task completed successfully!";

        // Reload tasks and update statistics
        await loadTasks();

    } catch (error) {
        message.textContent = error.message;
        console.error("Complete task error:", error);
    }
}

// ============================================
// DELETE TASK
// ============================================

async function deleteTask(taskId) {
    try {
        const response = await apiRequest(
            `/tasks/${taskId}`,
            {
                method: "DELETE"
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Could not delete task."
            );
        }

        message.textContent =
            "Task deleted successfully!";

        await loadTasks();

    } catch (error) {
        message.textContent = error.message;
        console.error("Delete task error:", error);
    }
}

// ============================================
// LOGOUT
// ============================================

if (logoutButton) {
    logoutButton.addEventListener("click", () => {
        showAuth();

        message.textContent = "";

        authMessage.textContent =
            "You have logged out successfully.";
    });
}

// ============================================
// CHECK EXISTING SESSION
// ============================================

if (getToken()) {
    showDashboard();
} else {
    showAuth();
}

// ============================================
// END OF LIFEPILOT AI FRONTEND
// ============================================
