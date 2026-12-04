// Leadlike chat widget: floating button + panel (Shadow DOM, no cookies, no storage).
(function () {
  var API = "https://leadlike-chat.maxime-507.workers.dev";
  var host = document.createElement("div");
  host.id = "leadlike-chat";
  document.body.appendChild(host);
  var root = host.attachShadow({ mode: "open" });
  root.innerHTML =
    '<style>' +
    ':host{all:initial}*{box-sizing:border-box;font-family:Poppins,system-ui,sans-serif}' +
    '.fab{position:fixed;right:18px;bottom:18px;z-index:2147483000;border:0;border-radius:999px;background:#0072bc;color:#fff;font:600 15px Poppins,system-ui,sans-serif;padding:14px 20px;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.22)}' +
    '.fab:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #ffd23f;outline-offset:2px}' +
    '.panel{position:fixed;right:18px;bottom:18px;z-index:2147483001;width:min(380px,calc(100vw - 24px));height:min(560px,calc(100vh - 24px));background:#fff;border-radius:16px;box-shadow:0 12px 40px rgba(0,0,0,.28);display:none;flex-direction:column;overflow:hidden}' +
    '.panel.open{display:flex}' +
    'header{background:#4a4d4f;color:#fff;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;font-weight:600}header b{color:#7cc4f2}' +
    'header button{background:none;border:0;color:#fff;font-size:22px;cursor:pointer;line-height:1}' +
    '.log{flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:8px;background:#f6f4f4}' +
    '.b{max-width:86%;padding:9px 13px;border-radius:14px;line-height:1.45;font-size:14.5px;white-space:pre-wrap;overflow-wrap:anywhere}' +
    '.b.model{align-self:flex-start;background:#fff;color:#2b2d2f}.b.user{align-self:flex-end;background:#0072bc;color:#fff}' +
    '.card{align-self:stretch;background:#fff;border:1px solid #d8d8d8;border-radius:12px;padding:12px;font-size:13.5px;color:#2b2d2f}' +
    '.card dl{margin:6px 0;display:grid;grid-template-columns:max-content 1fr;gap:3px 10px}.card dt{color:#666}.card dd{margin:0;overflow-wrap:anywhere}' +
    '.go{margin-top:8px;border:0;border-radius:10px;background:#0072bc;color:#fff;font-weight:600;padding:10px 14px;cursor:pointer}' +
    '.err{color:#b91c1c;font-size:13px;padding:0 14px 6px;background:#f6f4f4}' +
    'form{display:flex;gap:8px;padding:10px 12px;border-top:1px solid #e3e3e3;background:#fff}' +
    'input{flex:1;min-width:0;padding:11px 12px;border:1px solid #c9c9c9;border-radius:10px;font-size:15px}' +
    'form button{border:0;border-radius:10px;background:#0072bc;color:#fff;font-weight:600;padding:0 14px;cursor:pointer}button:disabled{opacity:.5}' +
    '.hp{position:absolute;left:-9999px;opacity:0}' +
    '@media(prefers-reduced-motion:no-preference){.panel{transition:opacity .15s}}' +
    '</style>' +
    '<button class="fab" aria-label="Ouvrir le chat Leadlike">💬 Une question ?</button>' +
    '<section class="panel" role="dialog" aria-label="Chat Leadlike"><header><span>Lead<b>like</b></span><button class="x" aria-label="Fermer">×</button></header>' +
    '<div class="log" role="log" aria-live="polite"></div><div class="err" hidden></div>' +
    '<form autocomplete="off"><input class="hp" tabindex="-1" aria-hidden="true"><input class="in" type="text" maxlength="800" placeholder="Écris ton message…" aria-label="Ton message"><button type="submit">Envoyer</button></form></section>';
  var $ = function (s) { return root.querySelector(s); };
  var fab = $(".fab"), panel = $(".panel"), log = $(".log"), err = $(".err"), inp = $(".in"), form = $("form"), send = $("form button");
  var history = [], lead = {}, busy = false, done = false, card = null, greeted = false, n = 0;

  function bubble(role, text) { var d = document.createElement("div"); d.className = "b " + role; d.dir = "auto"; d.textContent = text; log.appendChild(d); log.scrollTop = log.scrollHeight; return d; }
  function showErr(m) { err.textContent = m || ""; err.hidden = !m; }
  function post(path, body) { return fetch(API + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }); }
  function renderCard() {
    if (card) card.remove();
    card = document.createElement("div"); card.className = "card";
    var h = document.createElement("strong"); h.textContent = "Ce que je transmets à Leadlike"; card.appendChild(h);
    var dl = document.createElement("dl");
    [["Prénom", lead.first_name], ["Nom", lead.last_name], ["E-mail", lead.email], ["Message", lead.summary]].forEach(function (p) { if (!p[1]) return; var a = document.createElement("dt"), b = document.createElement("dd"); a.textContent = p[0]; b.textContent = p[1]; b.dir = "auto"; dl.append(a, b); });
    card.appendChild(dl);
    if (!done) { var g = document.createElement("button"); g.className = "go"; g.type = "button"; g.textContent = "Envoyer ma demande"; g.onclick = submitLead; card.appendChild(g); }
    log.appendChild(card); log.scrollTop = log.scrollHeight;
  }
  function submitLead() {
    if (done) return; showErr("");
    post("/lead", { lead: lead, hp: $(".hp").value }).then(function () { done = true; renderCard(); bubble("model", "Merci ! Ta demande est envoyée. Leadlike te répondra par e-mail."); inp.disabled = true; send.disabled = true; }).catch(function () { showErr("L'envoi a échoué. Réessaie dans un instant."); });
  }
  function open() { panel.classList.add("open"); fab.style.display = "none"; if (!greeted) { greeted = true; bubble("model", "Salut ! Raconte-moi ton idée en quelques mots : c'est quoi, et pour qui ? Leadlike ne vend rien : je t'aide juste à la formuler."); } inp.focus(); }
  function close() { panel.classList.remove("open"); fab.style.display = ""; fab.focus(); }
  fab.addEventListener("click", open); $(".x").addEventListener("click", close);
  root.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  form.addEventListener("submit", function (e) {
    e.preventDefault(); var t = inp.value.trim(); if (!t || busy || done) return;
    if (++n > 20) { showErr("Limite de messages atteinte. Utilise le formulaire de la page."); return; }
    showErr(""); inp.value = ""; history.push({ role: "user", text: t }); bubble("user", t); busy = true; send.disabled = true;
    var wait = bubble("model", "…");
    post("/chat", { history: history, lead: lead }).then(function (r) { wait.remove(); bubble("model", r.reply); history.push({ role: "model", text: r.reply }); lead = r.lead || lead; if (r.ready) renderCard(); else if (card) { card.remove(); card = null; } })
      .catch(function () { wait.remove(); history.pop(); n--; showErr("Le chat est indisponible pour l'instant. Utilise le formulaire de la page."); })
      .then(function () { busy = false; send.disabled = false; inp.focus(); });
  });
})();
