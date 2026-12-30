// S3-T38: Imports Task class, renders DOM safely, and uses event delegation on #taskList
import { Task } from "./task.js";

let nextId = 4;
const tasks = [
  new Task(1, "Review ES6 class constructor & methods", true),
  new Task(2, "Wire event delegation on parent <ul>", false),
  new Task(3, "Test 300 ms debounce on trace.html", false),
];

const listEl = document.getElementById("taskList");
const formEl = document.getElementById("taskForm");
const inputEl = document.getElementById("taskInput");
const summaryEl = document.getElementById("taskSummary");

function renderTasks() {
  listEl.innerHTML = "";
  if (tasks.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty-row";
    empty.textContent = "No tasks yet. Add one above.";
    listEl.appendChild(empty);
  } else {
    for (const task of tasks) {
      const li = document.createElement("li");
      li.className = `task-item${task.completed ? " is-done" : ""}`;
      li.dataset.id = String(task.id);

      const left = document.createElement("button");
      left.type = "button";
      left.className = "task-toggle";
      left.dataset.action = "toggle";
      left.setAttribute("aria-pressed", String(task.completed));
      left.textContent = `${task.completed ? "✓" : "○"} ${task.title}`;

      const del = document.createElement("button");
      del.type = "button";
      del.className = "task-delete";
      del.dataset.action = "delete";
      del.textContent = "Delete";
      del.setAttribute("aria-label", `Delete ${task.title}`);

      li.append(left, del);
      listEl.appendChild(li);
    }
  }

  const doneCount = tasks.filter((t) => t.completed).length;
  summaryEl.textContent = `${doneCount} / ${tasks.length} completed`;
}

formEl.addEventListener("submit", (event) => {
  event.preventDefault();
  const title = inputEl.value.trim();
  if (!title) return;
  tasks.push(new Task(nextId++, title, false));
  inputEl.value = "";
  inputEl.focus();
  renderTasks();
});

// Single delegated listener handles toggle and delete for all current and future rows
listEl.addEventListener("click", (event) => {
  const actionBtn = event.target.closest("button[data-action]");
  const row = event.target.closest("li[data-id]");
  if (!actionBtn || !row) return;

  const id = Number(row.dataset.id);
  const idx = tasks.findIndex((t) => t.id === id);
  if (idx === -1) return;

  if (actionBtn.dataset.action === "toggle") {
    tasks[idx].toggle();
    renderTasks();
  } else if (actionBtn.dataset.action === "delete") {
    tasks.splice(idx, 1);
    renderTasks();
  }
});

renderTasks();