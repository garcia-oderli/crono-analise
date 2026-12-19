const API = "/items/";
let editingId = null;

const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function showPage(id) {
  document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
  $(id).classList.add("active");
  window.scrollTo(0, 0);
}

function toast(msg, error = false) {
  const t = $("toast");
  t.textContent = msg;
  t.className = "toast show" + (error ? " error" : "");
  setTimeout(() => (t.className = "toast"), 2500);
}

async function api(url, opts = {}) {
  const res = await fetch(url, { headers: { "Content-Type": "application/json" }, ...opts });
  if (!res.ok) {
    let detail = res.statusText;
    try { const j = await res.json(); detail = typeof j.detail === "string" ? j.detail : JSON.stringify(j.detail); } catch {}
    throw new Error(detail);
  }
  return res.status === 204 ? null : res.json();
}

const fmtDate = (s) => (s ? new Date(s).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" }) : "—");
const fmtDur = (m) => (m == null ? "—" : m >= 60 ? `${Math.floor(m / 60)}h${String(m % 60).padStart(2, "0")}` : `${m} min`);
const toLocalInput = (s) => {
  if (!s) return "";
  const d = new Date(s);
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
};

function itemHTML(i) {
  return `<div class="item" onclick="openDetail(${i.id})">
    <div><div class="item-title">${esc(i.title)}</div>
    <div class="item-meta">${fmtDate(i.start_time)} · ${fmtDur(i.duration_minutes)}</div></div>
    <span class="badge">${esc(i.category || "—")}</span></div>`;
}

async function loadHome() {
  try {
    const all = await api(API + "?limit=1000");
    $("studyCount").textContent = `${all.length} estudo(s)`;
    $("recentList").innerHTML = all.length ? all.slice(0, 5).map(itemHTML).join("") : '<div class="empty-msg">Nenhum estudo ainda.</div>';
  } catch (e) {
    $("recentList").innerHTML = `<div class="empty-msg">Erro: ${esc(e.message)}</div>`;
  }
}

async function loadStudies() {
  const cat = $("filterCategory").value.trim();
  const q = new URLSearchParams({ limit: 1000 });
  if (cat) q.set("category", cat);
  try {
    const items = await api(API + "?" + q);
    $("studyList").innerHTML = items.length ? items.map(itemHTML).join("") : '<div class="empty-msg">Nenhum estudo encontrado.</div>';
  } catch (e) {
    $("studyList").innerHTML = `<div class="empty-msg">Erro: ${esc(e.message)}</div>`;
  }
}

async function openDetail(id) {
  try {
    const i = await api(API + id);
    const row = (k, v) => `<div class="detail-row"><span>${k}</span><span>${v}</span></div>`;
    $("detailContent").innerHTML = `<h2 class="page-title">${esc(i.title)}</h2>
      ${row("Descrição", esc(i.description || "—"))}${row("Categoria", esc(i.category || "—"))}
      ${row("Início", fmtDate(i.start_time))}${row("Fim", fmtDate(i.end_time))}
      ${row("Duração", fmtDur(i.duration_minutes))}${row("Tags", esc(i.tags || "—"))}
      <div class="actions">
        <button class="btn-primary" onclick="startEdit(${i.id})">Editar</button>
        <button class="btn-danger" onclick="deleteStudy(${i.id})">Excluir</button>
      </div>`;
    showPage("pageDetail");
  } catch (e) { toast(e.message, true); }
}

function formPayload() {
  const v = (id) => $(id).value.trim();
  const start = $("newStart").value, end = $("newEnd").value;
  let dur = v("newDuration") === "" ? null : parseInt(v("newDuration"), 10);
  if (dur == null && start && end) dur = Math.max(0, Math.round((new Date(end) - new Date(start)) / 60000));
  return {
    title: v("newTitle"),
    description: v("newDesc") || null,
    category: v("newCategory") || "general",
    start_time: start,
    end_time: end || null,
    duration_minutes: dur,
    tags: v("newTags") || null,
  };
}

function resetForm() {
  editingId = null;
  $("formNewStudy").reset();
  document.querySelector("#pageNewStudy .page-title").textContent = "Novo Estudo";
  document.querySelector("#formNewStudy button[type=submit]").textContent = "Criar Estudo";
}

function newStudy() { resetForm(); showPage("pageNewStudy"); }

async function startEdit(id) {
  try {
    const i = await api(API + id);
    editingId = id;
    $("newTitle").value = i.title;
    $("newDesc").value = i.description || "";
    $("newCategory").value = i.category || "";
    $("newStart").value = toLocalInput(i.start_time);
    $("newEnd").value = toLocalInput(i.end_time);
    $("newDuration").value = i.duration_minutes ?? "";
    $("newTags").value = i.tags || "";
    document.querySelector("#pageNewStudy .page-title").textContent = "Editar Estudo";
    document.querySelector("#formNewStudy button[type=submit]").textContent = "Salvar alterações";
    showPage("pageNewStudy");
  } catch (e) { toast(e.message, true); }
}

async function deleteStudy(id) {
  if (!confirm("Excluir este estudo?")) return;
  try {
    await api(API + id, { method: "DELETE" });
    toast("Estudo excluído");
    await loadStudies(); await loadHome();
    showPage("pageStudies");
  } catch (e) { toast(e.message, true); }
}

function bars(rows, label, fmt) {
  const max = Math.max(...rows.map((r) => r.minutes), 1);
  return `<div class="bars">${rows.map((r) => `<div class="bar-row">
    <div class="bar-name" title="${esc(label(r))}">${esc(label(r))}</div>
    <div class="bar-track"><div class="bar-fill" style="width:${(100 * r.minutes) / max}%"></div></div>
    <div class="bar-val">${fmt(r)}</div></div>`).join("")}</div>`;
}

async function loadReport() {
  const q = new URLSearchParams();
  if ($("repStart").value) q.set("start_date", $("repStart").value);
  if ($("repEnd").value) q.set("end_date", $("repEnd").value);
  try {
    const r = await api("/reports/summary?" + q);
    if (!r.total_entries) { $("reportContent").innerHTML = '<div class="empty-msg">Sem lançamentos no período.</div>'; return; }
    const kpi = (v, l) => `<div class="kpi"><b>${v}</b><span>${l}</span></div>`;
    $("reportContent").innerHTML = `<div class="kpis">
      ${kpi(r.total_entries, "lançamentos")}${kpi(fmtDur(r.total_minutes), "tempo total")}
      ${kpi(fmtDur(Math.round(r.avg_minutes)), "média por lançamento")}${kpi(r.no_duration, "sem duração")}</div>
      <div class="section-label">POR CATEGORIA</div>
      ${bars(r.by_category, (x) => x.category, (x) => `${fmtDur(x.minutes)} · ${x.pct}%`)}
      <div class="section-label">POR DIA</div>
      ${bars(r.by_day, (x) => new Date(x.day + "T00:00").toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" }), (x) => fmtDur(x.minutes))}`;
  } catch (e) { $("reportContent").innerHTML = `<div class="empty-msg">Erro: ${esc(e.message)}</div>`; }
}

$("formNewStudy").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const body = JSON.stringify(formPayload());
  try {
    if (editingId) await api(API + editingId, { method: "PUT", body });
    else await api(API, { method: "POST", body });
    toast(editingId ? "Estudo atualizado" : "Estudo criado");
    resetForm();
    await loadHome(); await loadStudies();
    showPage("pageStudies");
  } catch (e) { toast(e.message, true); }
});

$("filterCategory").addEventListener("keydown", (e) => { if (e.key === "Enter") loadStudies(); });

// Ajusta os botões do HTML: "Novo Estudo" limpa o form; voltar do form vai pra home
document.querySelector(".card-primary").setAttribute("onclick", "newStudy()");
$("btnLogin").title = "Login ainda não implementado";

loadHome();
