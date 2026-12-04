// Mobile menu
const menu = document.querySelector('.menu'), nav = document.getElementById('nav');
if (menu) menu.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  menu.setAttribute('aria-expanded', open);
  menu.textContent = open ? 'Close' : 'Menu';
});

// Gallery viewer
const tiles = [...document.querySelectorAll('.tile')];
if (tiles.length) {
  const lb = document.createElement('div');
  lb.className = 'lb';
  lb.setAttribute('role', 'dialog');
  lb.setAttribute('aria-modal', 'true');
  lb.setAttribute('aria-label', 'Photo viewer');
  lb.innerHTML = '<img alt=""><button class="x">Close</button><button class="prev" aria-label="Previous photo">‹</button><button class="next" aria-label="Next photo">›</button><div class="count"></div>';
  document.body.append(lb);
  const big = lb.querySelector('img'), count = lb.querySelector('.count');
  let i = 0, last = null;
  const show = n => {
    i = (n + tiles.length) % tiles.length;
    big.src = tiles[i].href;
    big.alt = tiles[i].querySelector('img').alt;
    count.textContent = `${i + 1} of ${tiles.length}`;
  };
  const close = () => { lb.classList.remove('open'); document.body.style.overflow = ''; last && last.focus(); };
  tiles.forEach((t, n) => t.addEventListener('click', ev => {
    ev.preventDefault(); last = t; show(n);
    lb.classList.add('open'); document.body.style.overflow = 'hidden';
    lb.querySelector('.x').focus();
  }));
  lb.querySelector('.x').onclick = close;
  lb.querySelector('.prev').onclick = () => show(i - 1);
  lb.querySelector('.next').onclick = () => show(i + 1);
  lb.addEventListener('click', ev => { if (ev.target === lb) close(); });
  document.addEventListener('keydown', ev => {
    if (!lb.classList.contains('open')) return;
    if (ev.key === 'Escape') close();
    if (ev.key === 'ArrowLeft') show(i - 1);
    if (ev.key === 'ArrowRight') show(i + 1);
  });
  let x0 = null;
  lb.addEventListener('touchstart', ev => { x0 = ev.touches[0].clientX; }, { passive: true });
  lb.addEventListener('touchend', ev => {
    if (x0 === null) return;
    const dx = ev.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
    x0 = null;
  });
}

// Enquiry form
const form = document.getElementById('enquiry');
if (form) {
  const type = new URLSearchParams(location.search).get('type');
  if (type) [...form.type.options].forEach(o => { if (o.value === type) o.selected = true; });
  const status = form.querySelector('.status');
  const say = (msg, cls) => { status.innerHTML = msg; status.className = 'status ' + cls; };
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    let bad = null;
    ['name', 'phone', 'type'].forEach(f => {
      const el = form[f], empty = !el.value.trim();
      el.setAttribute('aria-invalid', empty);
      if (empty && !bad) bad = el;
    });
    if (form.email.value && !form.email.checkValidity()) { form.email.setAttribute('aria-invalid', true); bad = bad || form.email; }
    if (bad) { say('Please fill in your name, phone number and what it is for.', 'err'); bad.focus(); return; }
    const key = form.dataset.key;
    if (!key) { say(`The form isn't connected yet. Please message me on <a href="${form.dataset.ig}">Instagram</a> for now.`, 'err'); return; }
    const data = Object.fromEntries(new FormData(form));
    data.access_key = key;
    const btn = form.querySelector('button[type=submit]');
    btn.disabled = true; btn.textContent = 'Sending…';
    try {
      const r = await fetch('https://api.web3forms.com/submit', {
        method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data)
      });
      const j = await r.json();
      if (!j.success) throw new Error(j.message);
      form.reset();
      say('Sent. Thank you! I\'ll get back to you soon, usually within a day.', 'ok');
    } catch (err) {
      say(`That didn't go through. Please try again, or message me on <a href="${form.dataset.ig}">Instagram</a>.`, 'err');
    } finally {
      btn.disabled = false; btn.textContent = 'Send enquiry';
    }
  });
}
