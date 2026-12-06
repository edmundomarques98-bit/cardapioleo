import sys,re
src=open(sys.argv[1],encoding='utf-8').read()
CSS=r'''
  /* =========================================================
     EFEITO VIDRO + DESTAQUE AO ROLAR (prévia)
     Fundo: luzes suaves de caramelo/areia atrás do vidro.
     ========================================================= */
  .ambient { position: fixed; inset: 0; z-index: -1; pointer-events: none; overflow: hidden; background: var(--red); }
  .ambient span { position: absolute; border-radius: 50%; filter: blur(60px); opacity: .55; }
  .ambient span:nth-child(1) { width: 70vw; height: 70vw; left: -25vw; top: 8vh; background: radial-gradient(circle, rgba(159,105,40,.85), transparent 70%); }
  .ambient span:nth-child(2) { width: 60vw; height: 60vw; right: -22vw; top: 45vh; background: radial-gradient(circle, rgba(238,182,98,.45), transparent 70%); }
  .ambient span:nth-child(3) { width: 80vw; height: 80vw; left: 10vw; bottom: -45vw; background: radial-gradient(circle, rgba(75,8,11,.9), transparent 70%); opacity: .8; }
  html { background: var(--red); }
  body { background: transparent; }

  /* Nav em vidro */
  .nav { background: rgba(75,8,11,.55); -webkit-backdrop-filter: blur(16px) saturate(140%); backdrop-filter: blur(16px) saturate(140%); border-bottom: 1px solid rgba(238,182,98,.28); }

  /* Cartão em vidro */
  .card {
    position: relative; isolation: isolate;
    background: linear-gradient(150deg, rgba(255,255,255,.13) 0%, rgba(255,255,255,.05) 38%, rgba(110,20,23,.42) 100%);
    border: 1px solid rgba(255,255,255,.16);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.22), 0 14px 34px rgba(0,0,0,.28);
  }
  @supports ((-webkit-backdrop-filter: blur(1px)) or (backdrop-filter: blur(1px))) {
    .card { -webkit-backdrop-filter: blur(14px) saturate(130%); backdrop-filter: blur(14px) saturate(130%); }
  }
  /* reflexo de luz no topo do vidro */
  .card::before {
    content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; z-index: 2;
    background: linear-gradient(115deg, rgba(255,255,255,.16) 0%, rgba(255,255,255,0) 28%);
    mix-blend-mode: screen;
  }
  /* borda dourada que acende no destaque */
  .card::after {
    content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; z-index: 3;
    border: 1.5px solid var(--gold); opacity: 0;
    box-shadow: 0 0 0 1px rgba(238,182,98,.18), 0 18px 48px rgba(238,182,98,.22);
    transition: opacity .5s ease;
  }
  .gallery { background: rgba(75,8,11,.35); }
  .stepper, .pill span { background: rgba(255,255,255,.06); }
  .gallery__dots { z-index: 4; }

  /* ---------- DESTAQUE ----------
     Só transform/opacity (rápido no celular). O cartão não muda de lugar:
     ele só cresce/encolhe no próprio centro, então nada pula na tela. */
  .js-focus .card {
    transform: scale(.93); opacity: .6;
    transition: transform .55s cubic-bezier(.2,.7,.2,1), opacity .55s ease;
  }
  .js-focus .card.is-focus { transform: scale(1); opacity: 1; z-index: 1; }
  .js-focus .card.is-focus::after { opacity: 1; }
  .js-focus .card.is-focus .price { text-shadow: 0 0 18px rgba(238,182,98,.45); }

  /* Quem prefere menos movimento: sem crescer, só a borda acende */
  @media (prefers-reduced-motion: reduce) {
    .js-focus .card, .js-focus .card.is-focus { transform: none; opacity: 1; }
  }
'''
JS=r'''
/* ---------- DESTAQUE AO ROLAR ----------
   O cartão que está cruzando o meio da tela fica em destaque.
   Se o meio da tela cair no espaço entre dois cartões, o destaque
   continua no mesmo (evita ficar trocando/tremendo). */
function bindFocus() {
  const cards = [...document.querySelectorAll(".card")];
  if (!cards.length) return;
  document.documentElement.classList.add("js-focus");
  let current = null, ticking = false;
  const setFocus = (list) => {
    const key = list.map((c) => c.dataset.id).join();
    if (current === key) return;
    current = key;
    cards.forEach((c) => c.classList.toggle("is-focus", list.includes(c)));
  };
  const check = () => {
    ticking = false;
    const mid = window.innerHeight * 0.5;
    const rects = cards.map((c) => c.getBoundingClientRect());
    // cartões que cruzam a linha do meio (no computador podem ser 2 lado a lado)
    let hit = cards.filter((c, i) => rects[i].top <= mid && rects[i].bottom >= mid);
    if (!hit.length) {
      if (current && cards.some((c, i) => c.classList.contains("is-focus") && rects[i].bottom > 0 && rects[i].top < window.innerHeight)) return;
      let best = null, bd = Infinity;
      cards.forEach((c, i) => { const d = Math.min(Math.abs(rects[i].top - mid), Math.abs(rects[i].bottom - mid)); if (d < bd) { bd = d; best = i; } });
      hit = cards.filter((c, i) => Math.abs(rects[i].top - rects[best].top) < 4);
    }
    setFocus(hit);
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(check); } };
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll, { passive: true });
  // tocou num cartão: ele vira o destaque na hora
  cards.forEach((c) => c.addEventListener("pointerdown", () => setFocus([c]), { passive: true }));
  check();
}
'''
src=src.replace("  @media (prefers-reduced-motion: reduce) { * {", CSS+"  @media (prefers-reduced-motion: reduce) { * {",1)
src=src.replace("<body>\n","<body>\n<div class=\"ambient\" aria-hidden=\"true\"><span></span><span></span><span></span></div>\n",1)
src=src.replace("renderMenu();\nrenderCart();\nbindNav();","renderMenu();\nrenderCart();\nbindNav();\nbindFocus();",1)
src=src.replace("let toastT;",JS+"\nlet toastT;",1)
if len(sys.argv)>3 and sys.argv[3]=="previa":
    src=src.replace('assets/img/','../assets/img/')
    src=src.replace('<meta name="viewport"','<meta name="robots" content="noindex">\n<meta name="viewport"',1)
assert src.count("bindFocus")==2 and "ambient" in src
open(sys.argv[2],'w',encoding='utf-8').write(src)
