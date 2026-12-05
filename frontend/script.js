const API_URL = "http://127.0.0.1:8000";

const taskForm = document.getElementById("taskForm");
const taskList = document.getElementById("taskList");
const message = document.getElementById("message");

// Load all tasks
async function loadTasks() {
    try {
        const response = await fetch(`${API_URL}/tasks`);

        if (!response.ok) {
            throw new Error("Unable to load tasks");
        }

        const tasks = await response.json();

        taskList.innerHTML = "";

        if (tasks.length === 0) {
            taskList.textContent = "No tasks available. Add your first task!";
            return;
        }

        tasks.forEach(task => {
            const card = document.createElement("div");
            card.className = "task-card";

            const title = document.createElement("h3");
            title.textContent = task.title;

            const description = document.createElement("p");
            description.textContent = task.description || "No description";

            const dueDate = document.createElement("p");
            dueDate.textContent = "Due date: " + (task.due_date || "Not set");

            const status = document.createElement("p");
            status.textContent = "Status: " + task.status;

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete Task";

            deleteButton.addEventListener("click", () => {
                deleteTask(task.id);
            });

            card.append(title, description, dueDate, status, deleteButton);
            taskList.appendChild(card);
        });

    } catch (error) {
        taskList.textContent = "Error loading tasks. Check backend connection.";
        console.error("Load error:", error);
    }
}

// Add a new task with AI analysis
taskForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const task = {
        title: document.getElementById("title").value.trim(),
        description: document.getElementById("description").value.trim(),
        due_date: document.getElementById("due_date").value
    };

    if (!task.title) {
        message.textContent = "Please enter a task title.";
        return;
    }

    try {
        const response = await fetch(`${API_URL}/tasks`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(task)
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Could not add task");
        }

        message.textContent = "Task added successfully!";

        // Display AI analysis if provided by backend
        if (result.ai_analysis) {
            const analysis = result.ai_analysis;

            message.textContent +=
                " AI Priority: " + (analysis.priority || "Not available") +
                ". " + (analysis.suggestion || "");
        }

        taskForm.reset();
        await loadTasks();

    } catch (error) {
        message.textContent = "Error adding task: " + error.message;
        console.error("Add task error:", error);
    }
});

// Delete a task
async function deleteTask(taskId) {
    try {
        const response = await fetch(`${API_URL}/tasks/${taskId}`, {
            method: "DELETE"
        });

        if (!response.ok) {
            throw new Error("Could not delete task");
        }

        message.textContent = "Task deleted successfully!";
        await loadTasks();

    } catch (error) {
        message.textContent = "Error deleting task: " + error.message;
        console.error("Delete error:", error);
    }
}

// Load tasks when page opens
loadTasks();