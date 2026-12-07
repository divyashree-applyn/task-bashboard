const healthEl = document.querySelector("#health");
const statsEl = document.querySelector("#stats");
const tasksEl = document.querySelector("#tasks");
const form = document.querySelector("#task-form");
const formError = document.querySelector("#form-error");

async function api(path, options) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed (${response.status})`);
  }
  if (response.status === 204) return null;
  return response.json();
}

function showError(message) {
  formError.hidden = false;
  formError.textContent = message;
}

async function refresh() {
  const [health, stats, tasks] = await Promise.all([
    api("/api/health"),
    api("/api/stats"),
    api("/api/tasks"),
  ]);

  healthEl.textContent = health.status === "ok" ? "Online" : "Offline";
  healthEl.className = "health ok";

  statsEl.innerHTML = [
    ["Open", stats.open],
    ["Done", stats.done],
    ["Total", stats.total],
  ]
    .map(
      ([label, value]) =>
        `<article class="stat"><span>${label}</span><strong>${value}</strong></article>`
    )
    .join("");

  tasksEl.innerHTML = tasks.length
    ? tasks
        .map(
          (task) => `
          <article class="task ${task.status}">
            <div>
              <div class="title">${escapeHtml(task.title)}
                <span class="badge ${task.status}">${task.status}</span>
              </div>
              <div class="muted">${escapeHtml(task.owner)}</div>
            </div>
            <button class="ghost" data-toggle="${task.id}" data-status="${task.status}">
              ${task.status === "open" ? "Mark done" : "Reopen"}
            </button>
            <button class="ghost" data-delete="${task.id}">Delete</button>
          </article>`
        )
        .join("")
    : `<p class="muted">No tasks yet. Add one above.</p>`;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  formError.hidden = true;
  const data = new FormData(form);
  try {
    await api("/api/tasks", {
      method: "POST",
      body: JSON.stringify({
        title: data.get("title"),
        owner: data.get("owner") || "Team",
      }),
    });
    form.reset();
    form.owner.value = "You";
    await refresh();
  } catch (error) {
    showError(error.message);
  }
});

tasksEl.addEventListener("click", async (event) => {
  const button = event.target.closest("button");
  if (!button) return;
  formError.hidden = true;
  try {
    if (button.dataset.delete) {
      await api(`/api/tasks/${button.dataset.delete}`, { method: "DELETE" });
    }
    if (button.dataset.toggle) {
      const next = button.dataset.status === "open" ? "done" : "open";
      await api(`/api/tasks/${button.dataset.toggle}`, {
        method: "PATCH",
        body: JSON.stringify({ status: next }),
      });
    }
    await refresh();
  } catch (error) {
    showError(error.message);
  }
});

refresh().catch((error) => {
  healthEl.textContent = "Offline";
  healthEl.className = "health bad";
  showError(error.message);
});
