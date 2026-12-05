// Liste d'attente : le formulaire reste fermé tant que /api/waitlist ne répond pas {enabled:true}.
(function () {
  var form = document.querySelector('form.wl');
  if (!form) return;
  var fs = form.querySelector('fieldset');
  var msg = form.querySelector('.msg');
  var notice = document.getElementById('wl-notice');
  var t0 = Date.now();
  function say(key) { msg.textContent = form.getAttribute('data-' + key) || ''; }
  fetch('/api/waitlist', { headers: { Accept: 'application/json' } })
    .then(function (r) { return r.ok ? r.json() : { enabled: false }; })
    .then(function (d) {
      if (!d || d.enabled !== true) return;
      fs.disabled = false;
      if (notice) notice.hidden = true;
      form.querySelector('[name=t]').value = String(t0);
    })
    .catch(function () {});
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (fs.disabled) return;
    var data = new FormData(form);
    var body = {
      email: data.get('email'), role: data.get('role'), locales: data.getAll('locales'),
      message: data.get('message') || '', consent: data.get('consent') === 'yes',
      website: data.get('website') || '', t: Number(data.get('t')), lang: document.documentElement.lang
    };
    fs.disabled = true; say('sending');
    fetch('/api/waitlist', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .then(function (x) { if (x.ok) { say('ok'); form.reset(); } else { say(x.j && x.j.error === 'invalid' ? 'invalid' : 'error'); fs.disabled = false; } })
      .catch(function () { say('error'); fs.disabled = false; });
  });
})();
