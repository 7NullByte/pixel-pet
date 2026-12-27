const $ = (s) => document.querySelector(s);
const canvas = $("canvas"), ctx = canvas.getContext("2d"), map = new Image();
map.src = "assets/map.png";
const me = { x: 800, y: 580 }, seen = new Map(), keys = new Set();
let myName = "", target = null, outbox = null;

const ERRORS = {
  readme: "Dodaj do README profilu (repo o nazwie Twojego loginu) link do peta: /api/pet?user=TWOJ_LOGIN",
  pet: "Link do peta w README ma błędne parametry.",
  oauth: "Logowanie się nie udało, spróbuj ponownie.",
  setup: "Gra nie jest jeszcze skonfigurowana na serwerze.",
};
const error = location.hash.split("error=")[1];
if (ERRORS[error]) $("#msg").textContent = ERRORS[error];

async function sync() {
  const body = { x: Math.round(me.x), y: Math.round(me.y) };
  if (outbox) { body.say = outbox; outbox = null; }
  try {
    const res = await fetch("/api/game", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    $("#join").hidden = res.ok;
    if (ERRORS[data.error]) $("#msg").textContent = ERRORS[data.error];
    if (res.ok) {
      myName = data.me;
      for (const name of [...seen.keys()]) if (!data.players[name]) seen.delete(name);
      for (const [name, p] of Object.entries(data.players)) {
        const old = seen.get(name) || p;
        seen.set(name, { ...p, dx: old.dx ?? p.x, dy: old.dy ?? p.y });
      }
      $("#log").replaceChildren(...data.chat.map((m) => {
        const line = document.createElement("div");
        line.textContent = `${m.from}: ${m.text}`;
        return line;
      }));
      $("#log").scrollTop = 1e6;
    }
  } catch { /* offline: try again */ }
  setTimeout(sync, $("#join").hidden ? 1500 : 5000);
}

const free = (x, y) => ((x - 800) / 90) ** 2 + ((y - 460) / 70) ** 2 >= 1 && [[752,0,848,320],[0,432,1671,528],[600,320,1000,680],[752,680,848,940],[528,310,592,432],[1120,300,1184,432]].some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d);

function pet(p, name, x, y) {
  const art = p.pet || SPRITES[p.species] || SPRITES.cat;
  const fills = { x: "#1f2328", o: p.color, d: "#6b4a3a", w: "#ffffff" };
  [...art].forEach((c, i) => {
    if (!fills[c]) return;
    ctx.fillStyle = fills[c];
    ctx.fillRect(x - 28 + (i % 14) * 4, y - 40 + Math.floor(i / 14) * 4, 4, 4);
  });
  ctx.fillStyle = "#1f2328";
  for (const ex of [-10, 6]) ctx.fillRect(x + ex, y - 24, 4, 4);
  ctx.font = "bold 16px monospace"; ctx.textAlign = "center";
  ctx.lineWidth = 4; ctx.strokeStyle = "#1f2328"; ctx.fillStyle = "#fff";
  const label = `${p.name} @${name}`;
  ctx.strokeText(label, x, y - 46); ctx.fillText(label, x, y - 46);
}

let last = performance.now();
function frame(now) {
  const step = Math.min(now - last, 50) * 0.22; last = now;
  let vx = (keys.has("d") || keys.has("arrowright")) - (keys.has("a") || keys.has("arrowleft"));
  let vy = (keys.has("s") || keys.has("arrowdown")) - (keys.has("w") || keys.has("arrowup"));
  if (vx || vy) target = null;
  else if (target) {
    const dx = target.x - me.x, dy = target.y - me.y, d = Math.hypot(dx, dy);
    if (d < 4) target = null; else { vx = dx / d; vy = dy / d; }
  }
  if (free(me.x + vx * step, me.y)) me.x += vx * step;
  if (free(me.x, me.y + vy * step)) me.y += vy * step;
  ctx.drawImage(map, 0, 0, canvas.width, canvas.height);
  const all = [...seen].map(([name, p]) => {
    if (name === myName) return [p, name, me.x, me.y];
    p.dx += (p.x - p.dx) * 0.08; p.dy += (p.y - p.dy) * 0.08;
    return [p, name, p.dx, p.dy];
  }).sort((a, b) => a[3] - b[3]);
  for (const a of all) pet(...a);
  requestAnimationFrame(frame);
}

addEventListener("keydown", (e) => {
  if (e.target.id === "say") { if (e.key === "Escape") e.target.blur(); return; }
  if (e.key === "Enter") { e.preventDefault(); $("#say").focus(); return; }
  keys.add(e.key.toLowerCase());
});
addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase()));
addEventListener("blur", () => keys.clear());
canvas.addEventListener("pointerdown", (e) => {
  const r = canvas.getBoundingClientRect();
  target = { x: (e.clientX - r.left) * canvas.width / r.width, y: (e.clientY - r.top) * canvas.height / r.height };
  $("#say").blur();
});
$("#form").addEventListener("submit", (e) => {
  e.preventDefault();
  outbox = $("#say").value.trim() || null;
  $("#say").value = ""; $("#say").blur();
});
requestAnimationFrame(frame);
sync();
