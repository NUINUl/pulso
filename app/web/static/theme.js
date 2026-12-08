// Loaded in <head> so the right theme is applied before the page paints (no flash).
(function () {
  let saved = null;
  try { saved = localStorage.getItem("pulso-theme"); } catch (e) { /* storage may be blocked */ }
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  document.documentElement.dataset.theme = saved || (prefersDark ? "dark" : "light");
})();

function toggleTheme() {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("pulso-theme", next); } catch (e) { /* ignore */ }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-theme-toggle]").forEach((b) => b.addEventListener("click", toggleTheme));
});
