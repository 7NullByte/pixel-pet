const $ = (s) => document.querySelector(s);
const canvas = $("canvas"), ctx = canvas.getContext("2d"), map = new Image();
map.src = "assets/map.png";
const me = { x: 800, y: 580 }, seen = new Map(), keys = new Set();
let myName = "", target = null, bubbles = {}, localEmote = "", localEmoteUntil = 0;
const sprites = new Map();
const view = { s: 1, x: 0, y: 0 };
const MAP_W = 3344, MAP_H = 1884, VIEW_W = 1672, VIEW_H = 941, SPEED = 0.26;
const trail = [];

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

function position() {
  return { x: Math.round(me.x), y: Math.round(me.y), path: trail };
}

function record() {
  const x = Math.round(me.x), y = Math.round(me.y), last = trail[trail.length - 1];
  if (last && last[1] === x && last[2] === y) return;
  trail.push([Date.now(), x, y]);
  if (trail.length > 25) trail.shift();
}
setInterval(record, 100);

function receive(name, p) {
  const old = seen.get(name);
  const points = p.path || [];
  const newest = points.length ? points[points.length - 1][0] : 0;
  if (!old) return { ...p, dx: p.x, dy: p.y, queue: [], last: newest };
  const queue = old.queue;
  if (p.t !== old.t) {
    for (const [id, x, y] of points) if (id > old.last) queue.push([x, y]);
    const end = queue.length ? queue[queue.length - 1] : [old.dx, old.dy];
    if (end[0] !== p.x || end[1] !== p.y) queue.push([p.x, p.y]);
  }
  return Object.assign(old, p, { queue, last: Math.max(old.last, newest) });
}

function follow(p, ms) {
  let length = 0, from = [p.dx, p.dy];
  for (const to of p.queue) { length += Math.hypot(to[0] - from[0], to[1] - from[1]); from = to; }
  let step = ms * Math.max(SPEED * 0.5, length / 450);
  while (p.queue.length && step > 0) {
    const [x, y] = p.queue[0];
    const d = Math.hypot(x - p.dx, y - p.dy);
    if (d <= step) { p.dx = x; p.dy = y; step -= d; p.queue.shift(); }
    else { p.dx += (x - p.dx) * step / d; p.dy += (y - p.dy) * step / d; step = 0; }
  }
}

async function sync() {
  const body = position();
  try {
    const res = await fetch("/api/game", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const data = await res.json();
    $("#join").hidden = res.ok;
    if (!res.ok) $("#msg").textContent = (ERRORS[data.error] || "Server error " + res.status) + (data.code ? ` (${data.code})` : "");
    if (res.ok) {
      myName = data.me;
      if (window.PixelPetLife) {
        const mine = data.players[data.me];
        window.PixelPetLife.init(mine && mine.name ? mine.name : data.me);
      }
      for (const name of [...seen.keys()]) if (!data.players[name]) seen.delete(name);
      for (const [name, p] of Object.entries(data.players)) {
        seen.set(name, receive(name, p));
      }
      showChat(data);
    }
  } catch {
    $("#join").hidden = false;
    $("#msg").textContent = "No response from the game server, retrying…";
  }
  const company = seen.size > 1;
  setTimeout(sync, !$("#join").hidden || document.hidden ? 5000 : company ? 250 : 2000);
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
      body: JSON.stringify({ ...position(), say: text }) });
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

function resize() {
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.round(innerWidth * dpr);
  canvas.height = Math.round(innerHeight * dpr);
}
addEventListener("resize", resize);
resize();

function camera() {
  view.s = Math.max(canvas.width / VIEW_W, canvas.height / VIEW_H);
  const w = canvas.width / view.s, h = canvas.height / view.s;
  view.x = Math.max(0, Math.min(MAP_W - w, me.x - w / 2));
  view.y = Math.max(0, Math.min(MAP_H - h, me.y - h / 2));
  ctx.setTransform(view.s, 0, 0, view.s, -view.x * view.s, -view.y * view.s);
  ctx.imageSmoothingEnabled = false;
}

function dot(x, y, size, color, alpha = 1) {
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.fillRect(Math.round(x - size / 2), Math.round(y - size / 2), size, size);
  ctx.globalAlpha = 1;
}

function minimap() {
  const w = Math.min(canvas.width * 0.24, 320), k = w / MAP_W, h = MAP_H * k;
  const left = canvas.width - w - 10, top = canvas.height - h - 10;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = "#1a1430"; ctx.fillRect(left - 3, top - 3, w + 6, h + 6);
  if (map.complete && map.naturalWidth) ctx.drawImage(map, left, top, w, h);
  for (const [name, p] of seen) if (name !== myName) dot(left + p.dx * k, top + p.dy * k, 6, "#ff5c8a");
  dot(left + me.x * k, top + me.y * k, 10, "#1a1430");
  dot(left + me.x * k, top + me.y * k, 6, "#ffffff");
}

function ambient(t) {
  for (let i = 0; i < 100; i++) {
    const y = (i * 67 + t * 34) % MAP_H;
    const x = 2 * (690 + 11 * Math.sin(y / 90)) + ((i * 29) % 60) - 30;
    if ((y < 410 || y > 550) && (y < 1340 || y > 1480)) { dot(x, y, 4, "#e8fbff", 0.8); dot(x + 6, y, 4, "#e8fbff", 0.5); }
  }
  for (const [x, y] of [[612, 130], [1204, 118], [392, 506]])
    for (let i = 0; i < 5; i++) {
      const k = (t * 0.35 + i / 5) % 1;
      dot(x + Math.sin(k * 6 + i) * 8 + k * 26, y - k * 70, 8 + Math.round(k * 14), "#eef0f5", 0.55 * (1 - k));
    }
  for (let i = 0; i < 24; i++) {
    const k = (t * 0.9 + i / 24) % 1, side = i % 2 ? 1 : -1;
    dot(800 + side * k * (24 + (i % 3) * 12), 376 - Math.sin(k * Math.PI) * 34 + k * 70, 4, "#dff8ff", 0.9);
  }
  for (let i = 0; i < 14; i++) {
    const k = (t * 1.3 + i / 14) % 1;
    dot(520 + Math.sin(i * 9 + t * 4) * 12 * (1 - k), 630 - k * 52, 4, i % 2 ? "#ffcb47" : "#ff7b39", 1 - k);
  }
  [[190, 260], [1090, 250], [420, 800], [1500, 520], [700, 180]].forEach(([x, y], i) => {
    const bx = x + Math.sin(t * 0.7 + i * 2) * 60, by = y + Math.sin(t * 1.9 + i) * 28;
    const wing = Math.sin(t * 16 + i) > 0 ? 7 : 3, color = ["#ffd23f", "#ff8fb1", "#c9a0ff"][i % 3];
    dot(bx - wing, by, 6, color); dot(bx + wing, by, 6, color); dot(bx, by, 4, "#2b2a3a");
  });
  ctx.save();
  ctx.translate(1544, 196);
  ctx.rotate(t * 0.6);
  for (let i = 0; i < 4; i++) {
    ctx.rotate(Math.PI / 2);
    ctx.fillStyle = "#80522f"; ctx.fillRect(0, -3, 96, 6);
    ctx.fillStyle = "#fff4d6"; ctx.fillRect(24, 3, 70, 22);
    ctx.fillStyle = "#d8bd8b"; for (let x = 36; x < 94; x += 14) ctx.fillRect(x, 3, 3, 22);
  }
  ctx.fillStyle = "#2b2a3a"; ctx.fillRect(-8, -8, 16, 16);
  ctx.restore();
}

const free = (x, y) => ((x - 800) / 90) ** 2 + ((y - 460) / 70) ** 2 >= 1 && [[752,0,848,320],[0,432,3344,528],[600,320,1000,680],[752,680,848,1884],[528,310,592,432],[1120,300,1184,432],[176,356,320,416],[224,390,288,432],[144,528,192,688],[152,688,184,756],[0,1360,3344,1456],[2400,0,2496,1884],[1984,240,2056,432],[1880,100,2160,260],[2880,320,2952,432],[2780,300,3060,360],[1984,528,2056,660],[1992,660,2048,840],[2496,840,2800,912],[2760,760,3040,1000],[360,1120,432,1360],[240,1080,560,1160],[360,1456,432,1680],[260,1640,540,1720],[2840,1456,2912,1640],[2720,1620,3040,1720],[1120,1456,1192,1600],[1040,1580,1320,1700]].some(([a, b, c, d]) => x >= a && x <= c && y >= b && y <= d);

function pet(p, name, x, y) {
  const src = `/api/game?a=sprite&u=${name}&v=${p.v}`;
  let img = sprites.get(src);
  if (!img) { img = new Image(); img.src = src; sprites.set(src, img); }
  const moving = Math.abs(x - (p.lx ?? x)) + Math.abs(y - (p.ly ?? y)) > 0.3;
  p.lx = x; p.ly = y;
  const now = performance.now();
  const hop = moving && Math.floor(now / 140) % 2 ? 4 : 0;
  const idleBob = moving ? 0 : Math.round(Math.sin(now / 520 + (name.length % 5)) * 1.5);
  if (img.complete && img.naturalWidth) ctx.drawImage(img, x - 36, y - 56 - hop - idleBob, 72, 56);
  if (name === myName && localEmote && now < localEmoteUntil) {
    ctx.font = "bold 18px monospace"; ctx.textAlign = "center";
    ctx.fillStyle = "#ffd23f"; ctx.fillText(({ feed: "♥", play: "♪", pet: "♥", sleep: "Zz" })[localEmote] || "♥", x + 27, y - 82);
  }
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
  const ms = Math.min(now - last, 50), step = ms * SPEED; last = now;
  let vx = (keys.has("d") || keys.has("arrowright")) - (keys.has("a") || keys.has("arrowleft"));
  let vy = (keys.has("s") || keys.has("arrowdown")) - (keys.has("w") || keys.has("arrowup"));
  if (vx || vy) {
    target = null;
    const magnitude = Math.hypot(vx, vy);
    if (magnitude > 1) { vx /= magnitude; vy /= magnitude; }
  } else if (target) {
    const dx = target.x - me.x, dy = target.y - me.y, d = Math.hypot(dx, dy);
    if (d < 4) target = null; else { vx = dx / d; vy = dy / d; }
  }
  if (free(me.x + vx * step, me.y)) me.x += vx * step;
  if (free(me.x, me.y + vy * step)) me.y += vy * step;
  requestAnimationFrame(frame);
  camera();
  if (map.complete && map.naturalWidth) ctx.drawImage(map, 0, 0, MAP_W, MAP_H);
  const all = [...seen].map(([name, p]) => {
    if (name === myName) return [p, name, me.x, me.y];
    follow(p, ms);
    return [p, name, p.dx, p.dy];
  }).sort((a, b) => a[3] - b[3]);
  for (const a of all) pet(...a);
  ambient(now / 1000);
  minimap();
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
  target = { x: view.x + (e.clientX - r.left) * canvas.width / r.width / view.s,
    y: view.y + (e.clientY - r.top) * canvas.height / r.height / view.s };
  $("#say").blur();
});
$("#form").addEventListener("submit", (e) => {
  e.preventDefault();
  const text = $("#say").value.trim();
  if (!text) return $("#say").blur();
  $("#say").value = "";
  say(text);
});
window.addEventListener("pixelpet:emote", (event) => {
  localEmote = event.detail;
  localEmoteUntil = performance.now() + 1800;
});
requestAnimationFrame(frame);
sync();
