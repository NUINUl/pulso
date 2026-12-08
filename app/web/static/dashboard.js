const REFRESH_MS = 30_000;
const list = document.getElementById("monitors");
const errorBox = document.getElementById("error");
const upgradeBox = document.getElementById("upgrade");
const STATUS_LABEL = { up: "Up", down: "Down", unknown: "Pending" };
let user = null;

function showUpgrade(message) {
  document.getElementById("upgrade-text").textContent = message;
  upgradeBox.classList.add("show");
}

// Every API error goes through here: 401 sends you to login, 402 shows the upgrade banner
function handleError(err) {
  if (err.status === 401) return (window.location.href = "/login");
  if (err.status === 402) return showUpgrade(err.message);
  errorBox.textContent = err.message;
}

function renderUser() {
  document.getElementById("email").textContent = user.email;
  const plan = document.getElementById("plan");
  plan.textContent = user.plan;
  plan.classList.toggle("pro", user.plan === "pro");
  document.getElementById("status-link").href = `/s/${user.status_slug}`;
}

function renderStats(monitors) {
  const active = monitors.filter((m) => m.is_active);
  const withUptime = active.filter((m) => m.uptime_24h != null);
  const avg = withUptime.length
    ? (withUptime.reduce((sum, m) => sum + m.uptime_24h, 0) / withUptime.length).toFixed(1) + "%"
    : "–";
  const down = active.filter((m) => m.status === "down").length;

  document.getElementById("stat-total").textContent = monitors.length;
  document.getElementById("stat-up").textContent = active.filter((m) => m.status === "up").length;
  const downEl = document.getElementById("stat-down");
  downEl.textContent = down;
  downEl.classList.toggle("down", down > 0);
  document.getElementById("stat-uptime").textContent = avg;
  document.getElementById("usage").textContent = `${monitors.length} / ${user.max_monitors} monitors on your plan`;
}

function formatInterval(seconds) {
  return seconds >= 3600 ? `${seconds / 3600} h` : `${seconds / 60} min`;
}

function renderMonitors(monitors) {
  renderStats(monitors);
  if (monitors.length === 0) {
    list.innerHTML = `<tr><td colspan="7" class="empty">No monitors yet. Add your first website above.</td></tr>`;
    return;
  }
  list.innerHTML = monitors.map((m) => `
    <tr class="${m.is_active ? "" : "paused"}">
      <td><span class="pill ${m.status}">${m.is_active ? STATUS_LABEL[m.status] : "Paused"}</span></td>
      <td><div class="name">${esc(m.name)}</div><div class="url">${esc(m.url)}</div></td>
      <td class="num hide-sm">${formatInterval(m.interval_seconds)}</td>
      <td class="num">${m.uptime_24h != null ? m.uptime_24h + "%" : "–"}</td>
      <td class="num hide-sm">${m.last_latency_ms != null ? m.last_latency_ms + " ms" : "–"}</td>
      <td class="num hide-sm muted">${timeAgo(m.last_checked_at)}</td>
      <td class="actions">
        <button class="link" data-action="toggle" data-id="${m.id}" data-active="${m.is_active}" type="button">
          ${m.is_active ? "Pause" : "Resume"}</button>
        <button class="link danger" data-action="delete" data-id="${m.id}" type="button"
          aria-label="Delete ${esc(m.name)}">Delete</button>
      </td>
    </tr>`).join("");
}

async function load() {
  try {
    user = user ?? (await api("/auth/me"));
    renderUser();
    renderMonitors(await api("/monitors"));
  } catch (err) {
    handleError(err);
  }
}

document.getElementById("add-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.textContent = "";
  const button = document.getElementById("add");
  button.disabled = true;
  try {
    await api("/monitors", {
      method: "POST",
      body: {
        name: document.getElementById("name").value.trim(),
        url: document.getElementById("url").value.trim(),
        interval_seconds: Number(document.getElementById("interval").value),
      },
    });
    event.target.reset();
    upgradeBox.classList.remove("show");
    await load();
  } catch (err) {
    handleError(err);
  } finally {
    button.disabled = false;
  }
});

// One listener for every button in the table (event delegation)
list.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const id = button.dataset.id;
  try {
    if (button.dataset.action === "delete") {
      if (!confirm("Delete this monitor and its history?")) return;
      await api(`/monitors/${id}`, { method: "DELETE" });
    } else {
      await api(`/monitors/${id}`, { method: "PATCH", body: { is_active: button.dataset.active !== "true" } });
    }
    await load();
  } catch (err) {
    handleError(err);
  }
});

document.getElementById("logout").addEventListener("click", async () => {
  await api("/auth/logout", { method: "POST" }).catch(() => {});
  window.location.href = "/login";
});

load();
setInterval(load, REFRESH_MS);
