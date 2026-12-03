/* cursor-fx.js — pengikut kursor + percikan cahaya saat klik */
(function () {
  // Nonaktif di layar sentuh & jika user minta animasi dikurangi
  // Hanya nonaktif di perangkat yang benar-benar sentuh saja (HP/tablet)
  if (window.matchMedia("(hover: none) and (pointer: coarse)").matches) return;
  if (document.querySelector(".cfx-dot")) return;

  var COLORS = ["#fde68a", "#fcd34d", "#fbbf24", "#fff7d6", "#d4af76"];

  // ---- Style ----
  var css = document.createElement("style");
  css.textContent =
    ".cfx-dot,.cfx-ring{position:fixed;top:0;left:0;pointer-events:none;z-index:99999;border-radius:50%;will-change:transform;opacity:0;transition:opacity .25s}" +
    ".cfx-dot{width:8px;height:8px;margin:-4px 0 0 -4px;background:#fde68a;box-shadow:0 0 14px 4px rgba(252,211,77,.55)}" +
    ".cfx-ring{width:38px;height:38px;margin:-19px 0 0 -19px;border:1.5px solid rgba(252,211,77,.55);" +
    "transition:opacity .25s,width .25s,height .25s,margin .25s,background .25s,border-color .25s}" +
    ".cfx-ring.cfx-hover{width:60px;height:60px;margin:-30px 0 0 -30px;background:rgba(252,211,77,.10);border-color:rgba(253,230,138,.9)}" +
    ".cfx-ring.cfx-down{width:26px;height:26px;margin:-13px 0 0 -13px}" +
    ".cfx-canvas{position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:99998}";
  document.head.appendChild(css);

  // ---- Elemen ----
  var dot = document.createElement("div"); dot.className = "cfx-dot";
  var ring = document.createElement("div"); ring.className = "cfx-ring";
  var canvas = document.createElement("canvas"); canvas.className = "cfx-canvas";
  document.body.appendChild(canvas); document.body.appendChild(ring); document.body.appendChild(dot);
  console.log("cursor-fx aktif");
  var ctx = canvas.getContext("2d");

  function resize() {
    var d = window.devicePixelRatio || 1;
    canvas.width = innerWidth * d; canvas.height = innerHeight * d;
    ctx.setTransform(d, 0, 0, d, 0, 0);
  }
  resize(); addEventListener("resize", resize);

  // ---- Posisi kursor ----
  var mx = innerWidth / 2, my = innerHeight / 2;   // posisi mouse
  var rx = mx, ry = my;                            // posisi ring (tertinggal / smooth)
  var shown = false, lastTrail = 0;

  var sparks = [];   // partikel percikan & jejak
  var ripples = [];  // gelombang air

  addEventListener("mousemove", function (e) {
    mx = e.clientX; my = e.clientY;
    if (!shown) { shown = true; rx = mx; ry = my; dot.style.opacity = ring.style.opacity = 1; }
    // jejak cahaya halus
    var now = performance.now();
    if (now - lastTrail > 28) {
      lastTrail = now;
      sparks.push({ x: mx, y: my, vx: (Math.random() - .5) * .4, vy: (Math.random() - .5) * .4,
        life: 1, decay: .035, size: 2 + Math.random() * 2, color: COLORS[(Math.random() * COLORS.length) | 0], trail: true });
    }
  });
  document.addEventListener("mouseleave", function () { dot.style.opacity = ring.style.opacity = 0; shown = false; });

  // Efek membesar saat hover elemen interaktif
  var INTERACTIVE = "a,button,input,textarea,select,label,[role=button]";
  document.addEventListener("mouseover", function (e) {
    ring.classList.toggle("cfx-hover", !!(e.target.closest && e.target.closest(INTERACTIVE)));
  });

  // ---- Klik: percikan air / cahaya ----
  addEventListener("mousedown", function (e) {
    ring.classList.add("cfx-down");
    ripples.push({ x: e.clientX, y: e.clientY, r: 4, max: 70, life: 1 });
    ripples.push({ x: e.clientX, y: e.clientY, r: 0, max: 110, life: 1, delay: 6 });
    var n = 18;
    for (var i = 0; i < n; i++) {
      var a = (Math.PI * 2 * i) / n + Math.random() * .4;
      var s = 1.5 + Math.random() * 3.5;
      sparks.push({ x: e.clientX, y: e.clientY, vx: Math.cos(a) * s, vy: Math.sin(a) * s - .6,
        life: 1, decay: .018 + Math.random() * .02, size: 1.5 + Math.random() * 3.5,
        color: COLORS[(Math.random() * COLORS.length) | 0], g: .06 });
    }
  });
  addEventListener("mouseup", function () { ring.classList.remove("cfx-down"); });

  // ---- Loop animasi ----
  function frame() {
    // dot menempel, ring mengikuti dengan delay
    rx += (mx - rx) * .16; ry += (my - ry) * .16;
    dot.style.transform = "translate3d(" + mx + "px," + my + "px,0)";
    ring.style.transform = "translate3d(" + rx + "px," + ry + "px,0)";

    ctx.clearRect(0, 0, innerWidth, innerHeight);
    ctx.globalCompositeOperation = "lighter";

    // gelombang air
    for (var i = ripples.length - 1; i >= 0; i--) {
      var p = ripples[i];
      if (p.delay > 0) { p.delay--; continue; }
      p.r += (p.max - p.r) * .09; p.life -= .026;
      if (p.life <= 0) { ripples.splice(i, 1); continue; }
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.strokeStyle = "rgba(253,224,130," + (p.life * .7) + ")";
      ctx.lineWidth = 2 * p.life + .5; ctx.stroke();
    }

    // percikan & jejak
    for (var j = sparks.length - 1; j >= 0; j--) {
      var s = sparks[j];
      s.x += s.vx; s.y += s.vy; if (s.g) s.vy += s.g; s.vx *= .98;
      s.life -= s.decay;
      if (s.life <= 0) { sparks.splice(j, 1); continue; }
      ctx.globalAlpha = s.life;
      ctx.shadowBlur = 12; ctx.shadowColor = s.color; ctx.fillStyle = s.color;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.size * (s.trail ? s.life : 1), 0, Math.PI * 2); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.shadowBlur = 0;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();