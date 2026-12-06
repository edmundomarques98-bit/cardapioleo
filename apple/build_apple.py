import sys,re
live=open(sys.argv[1],encoding='utf-8').read()
top=open('/home/user/work/apple/top.html',encoding='utf-8').read()
wa=re.search(r'<svg class="wa-ico".*?</svg>',live,re.S).group(0)
top=top.replace('@@WA_ICON@@',wa)
js=re.search(r'\n<script>\n.*?\n</script>\n',live,re.S).group(0)
def rep(a,b):
    global js
    assert js.count(a)==1,a
    js=js.replace(a,b)
rep('''    <section id="${s.id}">
      <h2 class="sec-title">${esc(s.title)}</h2>
      ${s.sub ? `<p class="sec-sub">${esc(s.sub)}</p>` : `<div style="height:20px"></div>`}''',
'''    <section id="${s.id}">
      <div class="sec-head" data-reveal><h2 class="sec-title">${esc(s.title)}<span class="dot">.</span></h2>
      ${s.sub ? `<p class="sec-sub">${esc(s.sub)}</p>` : ""}</div>''')
rep('<article class="card" data-id','<article class="card glass" data-id')
rep('''  $("#cartbarCount").textContent''','''  $("#bagN").textContent = count; $("#bagN").classList.toggle("show", count > 0);
  $("#cartbarCount").textContent''')
rep('''$("#cartbar").addEventListener("click", () => openSheet(true));''','''$("#cartbar").addEventListener("click", () => openSheet(true));
$("#bag").addEventListener("click", () => openSheet(true));''')
EXTRA=r'''
/* ---------- DESTAQUE AO ROLAR ----------
   O cartão que cruza o meio da tela fica em destaque. Se o meio cair no
   espaço entre dois cartões, o destaque fica onde está (não treme). */
function bindFocus() {
  const cards = [...document.querySelectorAll(".card")];
  if (!cards.length) return;
  document.documentElement.classList.add("js-focus");
  let current = null;
  const setFocus = (list) => {
    const key = list.map((c) => c.dataset.id).join();
    if (current === key) return;
    current = key;
    cards.forEach((c) => c.classList.toggle("is-focus", list.includes(c)));
  };
  const check = () => {
    const mid = window.innerHeight * 0.5, vh = window.innerHeight;
    const rects = cards.map((c) => c.getBoundingClientRect());
    let hit = cards.filter((c, i) => rects[i].top <= mid && rects[i].bottom >= mid);
    if (!hit.length) {
      if (current && cards.some((c, i) => c.classList.contains("is-focus") && rects[i].bottom > 0 && rects[i].top < vh)) return;
      let best = 0, bd = Infinity;
      cards.forEach((c, i) => { const d = Math.min(Math.abs(rects[i].top - mid), Math.abs(rects[i].bottom - mid)); if (d < bd) { bd = d; best = i; } });
      hit = cards.filter((c, i) => Math.abs(rects[i].top - rects[best].top) < 4);
    }
    setFocus(hit);
  };
  onFrame(check);
  cards.forEach((c) => c.addEventListener("pointerdown", () => setFocus([c]), { passive: true }));
}

/* ---------- FOTO DA ABERTURA CRESCE AO ROLAR ---------- */
function bindStage() {
  const el = $("#stage");
  if (!el || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  onFrame(() => {
    const r = el.parentElement.getBoundingClientRect(), vh = window.innerHeight;
    const p = Math.min(1, Math.max(0, (vh - r.top) / (vh * 0.9)));
    el.style.setProperty("--s", (0.86 + 0.14 * p).toFixed(4));
  });
}

/* ---------- TEXTOS QUE SURGEM ---------- */
function bindReveal() {
  const els = document.querySelectorAll("[data-reveal]");
  if (!("IntersectionObserver" in window)) return;
  document.documentElement.classList.add("js-reveal");
  const io = new IntersectionObserver((ents) => ents.forEach((en) => {
    if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
  }), { rootMargin: "0px 0px -10% 0px" });
  els.forEach((el) => io.observe(el));
}

/* um único laço de rolagem (requestAnimationFrame) para tudo */
const frameFns = [];
let frameQueued = false;
function onFrame(fn) { frameFns.push(fn); fn(); }
const runFrame = () => { frameQueued = false; frameFns.forEach((f) => f()); };
const queueFrame = () => { if (!frameQueued) { frameQueued = true; requestAnimationFrame(runFrame); } };
window.addEventListener("scroll", queueFrame, { passive: true });
window.addEventListener("resize", queueFrame, { passive: true });
'''

OLD_SHEET = """function openSheet(open) {
  $("#sheet").classList.toggle("open", open);
  $("#sheetBg").classList.toggle("open", open);
  $("#sheet").setAttribute("aria-hidden", String(!open));
  document.body.style.overflow = open ? "hidden" : "";
  if (open) $("#closeSheet").focus();
}"""
NEW_SHEET = r"""/* Painel com mola (skill apple-design):
   - abre/fecha a partir da posição atual, dá pra pegar no meio do caminho;
   - arrastar pela alça segue o dedo 1:1, com resistência elástica pra cima;
   - ao soltar, projeta o impulso do dedo e decide se fecha ou volta. */
const sheetEl = $("#sheet"), scrimEl = $("#sheetBg");
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
let sy = 0, sv = 0, sTarget = 0, sRaf = 0, sH = 1, sheetIsOpen = false;
const paintSheet = () => {
  sheetEl.style.transform = `translate3d(0, ${sy.toFixed(2)}px, 0)`;
  scrimEl.style.opacity = Math.max(0, Math.min(1, 1 - sy / sH)).toFixed(3);
};
/* mola no formato da Apple: amortecimento (damping) e resposta (response, em s) */
function springTo(target, { damping = 1, response = 0.35, velocity, done } = {}) {
  cancelAnimationFrame(sRaf);
  sTarget = target; if (velocity != null) sv = velocity;
  const k = Math.pow((2 * Math.PI) / response, 2), c = (4 * Math.PI * damping) / response;
  let last = performance.now();
  const step = (now) => {
    const dt = Math.min(0.034, (now - last) / 1000); last = now;
    for (let i = 0; i < 4; i++) { const h = dt / 4; sv += (-k * (sy - sTarget) - c * sv) * h; sy += sv * h; }
    if (Math.abs(sv) < 4 && Math.abs(sy - sTarget) < 0.4) { sy = sTarget; sv = 0; paintSheet(); if (done) done(); return; }
    paintSheet(); sRaf = requestAnimationFrame(step);
  };
  sRaf = requestAnimationFrame(step);
}
function openSheet(open, velocity) {
  if (open === sheetIsOpen && velocity == null) return;
  sheetIsOpen = open;
  sheetEl.setAttribute("aria-hidden", String(!open));
  scrimEl.classList.toggle("open", open);
  document.body.style.overflow = open ? "hidden" : "";
  if (open) {
    if (!sheetEl.classList.contains("open")) { sheetEl.classList.add("open"); sH = sheetEl.offsetHeight || innerHeight; if (!sRaf || sy === 0) sy = sH; }
    sH = sheetEl.offsetHeight || innerHeight;
    if (reduceMotion.matches) { cancelAnimationFrame(sRaf); sy = 0; sheetEl.style.opacity = 0; paintSheet(); requestAnimationFrame(() => (sheetEl.style.opacity = 1)); }
    else springTo(0, velocity != null ? { damping: 0.8, response: 0.3, velocity } : { damping: 1, response: 0.35 });
    $("#closeSheet").focus({ preventScroll: true });
  } else {
    const hide = () => { sheetEl.classList.remove("open"); sRaf = 0; };
    if (reduceMotion.matches) { sheetEl.style.opacity = 0; scrimEl.style.opacity = 0; setTimeout(() => { sy = sH; paintSheet(); hide(); }, 200); }
    else springTo(sH, { damping: 1, response: 0.3, velocity, done: hide });
  }
}
sheetEl.style.transition = "opacity .2s ease";
(function dragSheet() {
  const handle = $("#sheetDrag");
  const project = (v, d = 0.998) => ((v / 1000) * d) / (1 - d);
  const rubber = (x, dim, c = 0.55) => (x * dim * c) / (dim + c * Math.abs(x));
  let startY = 0, base = 0, dragging = false, armed = false, hist = [];
  handle.addEventListener("pointerdown", (e) => {
    if (e.target.closest("button") || reduceMotion.matches) return;
    armed = true; dragging = false; startY = e.clientY; base = sy; hist = [{ y: e.clientY, t: e.timeStamp }];
    handle.setPointerCapture(e.pointerId);
    cancelAnimationFrame(sRaf); sv = 0; /* pegou no meio do caminho: para onde está */
  });
  handle.addEventListener("pointermove", (e) => {
    if (!armed) return;
    const dy = e.clientY - startY;
    if (!dragging && Math.abs(dy) < 10) return; /* folga de 10px antes de arrastar */
    dragging = true;
    const raw = base + dy;
    sy = raw < 0 ? rubber(raw, sH) : raw;
    paintSheet();
    hist.push({ y: e.clientY, t: e.timeStamp }); if (hist.length > 6) hist.shift();
  });
  const end = (e) => {
    if (!armed) return; armed = false;
    if (!dragging) { if (sy !== 0) openSheet(true, 0); return; }
    const a = hist[0], b = hist[hist.length - 1], dt = Math.max(1, b.t - a.t);
    const v = ((b.y - a.y) / dt) * 1000; /* px/s */
    const projected = sy + project(v);
    if (projected > sH * 0.5) openSheet(false, v); else openSheet(true, v);
  };
  handle.addEventListener("pointerup", end);
  handle.addEventListener("pointercancel", end);
})();"""
rep(OLD_SHEET, NEW_SHEET)
rep("""    addToCart(it, readSel(card, it), qty);
    const btn = e.currentTarget;""","""    const btn = e.currentTarget;
    if (navigator.vibrate) navigator.vibrate(8); /* vibra no mesmo quadro da confirmação */
    addToCart(it, readSel(card, it), qty);""")

rep('let toastT;',EXTRA+'\nlet toastT;')
rep('renderMenu();\nrenderCart();\nbindNav();','renderMenu();\nrenderCart();\nbindNav();\nbindReveal();\nbindFocus();\nbindStage();')
out=top+js+'</body>\n</html>\n'
if len(sys.argv)>3 and sys.argv[3]=='previa':
    out=out.replace('assets/img/','../assets/img/')
    out=out.replace('<meta name="viewport"','<meta name="robots" content="noindex">\n<meta name="viewport"',1)
open(sys.argv[2],'w',encoding='utf-8').write(out)
print(len(out))
