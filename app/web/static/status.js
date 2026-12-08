const slug = decodeURIComponent(window.location.pathname.split("/").pop());
const overall = document.getElementById("overall");
const list = document.getElementById("list");

async function load() {
  try {
    const data = await api(`/public/status/${encodeURIComponent(slug)}`);
    const down = data.monitors.filter((m) => m.status === "down").length;

    overall.className = `overall ${down ? "bad" : "ok"}`;
    overall.innerHTML = down
      ? `<span class="pill down">Down</span>${down} service${down > 1 ? "s are" : " is"} having problems`
      : `<span class="pill up">Up</span>All systems operational`;

    list.innerHTML = data.monitors.length
      ? data.monitors.map((m) => `
          <li>
            <span class="svc">${esc(m.name)}</span>
            <span style="display:flex; gap:16px; align-items:center;">
              <span class="mono muted" style="font-size:.82rem;">${m.uptime_24h != null ? m.uptime_24h + "% · 24h" : "no data yet"}</span>
              <span class="pill ${m.status}">${m.status === "unknown" ? "Pending" : m.status}</span>
            </span>
          </li>`).join("")
      : `<li class="muted">No services are being monitored yet.</li>`;

    document.getElementById("updated").textContent = `Updated ${new Date().toLocaleTimeString()}`;
    // Free plan pages carry the brand; Pro pages do not (a freemium upsell)
    document.getElementById("powered").innerHTML = data.branded ? `Powered by <a href="/login">Pulso</a>` : "";
  } catch (err) {
    overall.className = "overall bad";
    overall.textContent = err.status === 404 ? "Status page not found" : "Could not load status";
  }
}

// The owner sees a way back to the dashboard; public visitors do not
api("/auth/me")
  .then((me) => { if (me.status_slug === slug) document.getElementById("back").hidden = false; })
  .catch(() => {});

load();
setInterval(load, 60_000);
