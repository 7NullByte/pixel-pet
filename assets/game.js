const $ = (s) => document.querySelector(s);
const canvas = $("canvas"), ctx = canvas.getContext("2d"), map = new Image();
map.src = "assets/map.png";
const me = { x: 800, y: 580 }, seen = new Map(), keys = new Set();
let myName = "", target = null, bubbles = {};
const sprites = new Map();

const ERRORS = {
  readme: "Add your pet link to your profile README (the repo named after your login): /api/pet?user=YOUR_LOGIN",
  pet: "The pet link in your README has invalid parameters.",
  redis: "The Redis database rejected the connection. Check the REST URL and token in Vercel.",
  login: "Log in again to load your pet.",
  oauth: "Login failed, please try again.",
  setup: "The game is not configured on the server yet.",
};
const error = location.hash.split("error=")[1];
if (ERRORS[error]) $("#msg").textContent = ERRORS[error];

async function sync() {
  const body = { x: Math.round(me.x), y: Math.round(me.y) };
  try {
    const res = await fetch("/api/game", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    $("#join").hidden = res.ok;
    if (!res.ok) $("#msg").textContent = (ERRORS[data.error] || "Server error " + res.status) + (data.code ? ` (${data.code})` : "");
    if (res.ok) {
      myName = data.me;
      for (const name of [...seen.keys()]) if (!data.players[name]) seen.delete(name);
      for (const [name, p] of Object.entries(data.players)) {
        const old = seen.get(name) || p;
        seen.set(name, { ...p, dx: old.dx ?? p.x, dy: old.dy ?? p.y });
      }
      showChat(data);
    }
  } catch {
    $("#join").hidden = false;
    $("#msg").textContent = "No response from the game server, retrying…";
  }
  setTimeout(sync, $("#join").hidden ? 1500 : 5000);
}

function showChat(data) {
  bubbles = {};
  for (const m of data.chat) if (data.now - m.t < 8) bubbles[m.from] = m.text;
  $("#log").replaceChildren(...data.chat.map((m) => line(`${m.from}: ${m.text}`)));
  $("#log").scrollTop = 1e6;
}

function line(text) {
  const el = document.createElement("div");
  el.textContent = text;
  return el;
}

async function say(text) {
  let problem;
  try {
    const res = await fetch("/api/game", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ x: Math.round(me.x), y: Math.round(me.y), say: text }) });
    const data = await res.json();
    if (res.ok && data.sent) return showChat(data);
    problem = res.ok ? "too fast, wait 2 seconds" : `error ${res.status} ${data.error || ""} ${data.code || ""}`;
  } catch {
    problem = "no response from the server";
  }
  $("#say").value = text;
  $("#log").append(line("⚠ Not sent: " + problem));
  $("#log").scrollTop = 1e6;
}

const free = (x, y) => ((x - 800) / 90) ** 2 + ((y - 460) / 70) ** 2 >= 1 && [[752,0,848,320],[0,432,1671,528],[600,320,1000,680],[752,680,848,940],[528,310,592,432],[1120,300,1184,432],[176,356,320,416],[224,390,288,432],[144,528,192,688],[152,688,184,756]].some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d);

function pet(p, name, x, y) {
  const src = `/api/game?a=sprite&u=${name}&v=${p.v}`;
  let img = sprites.get(src);
  if (!img) { img = new Image(); img.src = src; sprites.set(src, img); }
  const moving = Math.abs(x - (p.lx ?? x)) + Math.abs(y - (p.ly ?? y)) > 0.3;
  p.lx = x; p.ly = y;
  const hop = moving && Math.floor(performance.now() / 140) % 2 ? 4 : 0;
  if (img.complete && img.naturalWidth) ctx.drawImage(img, x - 36, y - 56 - hop, 72, 56);
  ctx.font = "bold 16px monospace"; ctx.textAlign = "center";
  ctx.lineWidth = 4; ctx.strokeStyle = "#1f2328"; ctx.fillStyle = "#fff";
  const label = `${p.name} @${name}`;
  ctx.strokeText(label, x, y - 62); ctx.fillText(label, x, y - 62);
  if (bubbles[name]) {
    const t = bubbles[name].length > 40 ? bubbles[name].slice(0, 39) + "…" : bubbles[name];
    const w = ctx.measureText(t).width + 16;
    ctx.fillStyle = "#fff6df"; ctx.fillRect(x - w / 2, y - 106, w, 24);
    ctx.fillStyle = "#1a1430"; ctx.fillText(t, x, y - 89);
  }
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
  requestAnimationFrame(frame);
  if (map.complete && map.naturalWidth) ctx.drawImage(map, 0, 0, canvas.width, canvas.height);
  const all = [...seen].map(([name, p]) => {
    if (name === myName) return [p, name, me.x, me.y];
    p.dx += (p.x - p.dx) * 0.08; p.dy += (p.y - p.dy) * 0.08;
    return [p, name, p.dx, p.dy];
  }).sort((a, b) => a[3] - b[3]);
  for (const a of all) pet(...a);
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
  const text = $("#say").value.trim();
  if (!text) return $("#say").blur();
  $("#say").value = "";
  say(text);
});
requestAnimationFrame(frame);
sync();
