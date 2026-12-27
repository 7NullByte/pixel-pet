const OPTIONS = {
  species: ["cat", "dog", "fox", "panda", "frog", "blob", "ghost", "robot", "rabbit", "penguin", "owl", "dragon",
    "bear", "pig", "koala", "mouse", "lion", "unicorn", "alien", "hamster"],
  theme: ["dark", "light", "neon", "ocean", "forest", "transparent"],
  accessory: ["auto", "none", "bow", "crown", "glasses", "tophat",
    "headphones", "flower", "halo", "scarf", "partyhat", "cap", "monocle"],
};
const DEFAULTS = { user: "", name: "", species: "cat", theme: "dark", accessory: "auto", color: "", stats: "on", pet: "", face: "on", hide: "", vs: "" };
const $ = (id) => document.getElementById(id);
const state = { ...DEFAULTS };
let format = "markdown";
let timer;

function load() {
  const saved = new URLSearchParams(location.hash.slice(1));
  for (const key of Object.keys(DEFAULTS)) {
    const value = saved.get(key);
    if (value !== null && (!OPTIONS[key] || OPTIONS[key].includes(value) || value === "custom" || value === "auto")) state[key] = value;
  }
}

function buildUrl() {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(state)) {
    if (state.species !== "custom" && (key === "pet" || key === "face")) continue;
    if (value && (key === "user" || key === "species" || value !== DEFAULTS[key])) params.set(key, value);
  }
  return `${location.origin}/api/pet?${params}`;
}

function sync() {
  for (const key of ["user", "name"]) $(key).value = state[key];
  for (const key of Object.keys(OPTIONS)) {
    for (const button of $(key).children) button.setAttribute("aria-pressed", button.dataset.value === state[key]);
  }
  $("color").value = state.color ? `#${state.color}` : COLORS[state.species] || "#f4a259";
  $("defaultColor").disabled = !state.color;
  $("stats").checked = state.stats === "on";
  $("face").checked = state.face === "on";
  $("auto").checked = state.species === "auto";
  $("vs").value = state.vs;
  for (const box of document.querySelectorAll("[data-hide]")) box.checked = !state.hide.split(",").includes(box.dataset.hide);
}

function renderCode() {
  const url = buildUrl();
  const snippets = {
    markdown: `![pixel-pet](${url})`,
    html: `<img src="${url.replaceAll("&", "&amp;")}" alt="pixel-pet">`,
    url,
  };
  const ready = /^[A-Za-z0-9-]{1,39}$/.test(state.user);
  $("code").value = ready ? snippets[format] : "";
  $("copy").disabled = !ready;
  return ready;
}

function refresh(delay = 150) {
  sync();
  history.replaceState(null, "", "#" + new URLSearchParams(state));
  const ready = renderCode();
  clearTimeout(timer);
  const img = $("preview");
  $("demo").hidden = !!state.user;
  $("retry").hidden = true;
  if (!ready) {
    img.hidden = true;
    img.removeAttribute("src");
    $("status").textContent = state.user ? "Usernames use only letters, numbers and hyphens." : "Type your username to meet your pet.";
    return;
  }
  // keep the old pet on screen, dimmed, until the new one arrives
  img.classList.add("loading");
  if (img.hidden) $("status").textContent = "Loading your pet…";
  timer = setTimeout(() => {
    const url = buildUrl();
    if (img.getAttribute("src") === url && img.complete && img.naturalWidth) img.classList.remove("loading");
    else img.src = url;
  }, delay);
}

function set(key, value) {
  state[key] = value;
  refresh(["user", "name", "color", "pet"].includes(key) ? 600 : 150);
}

function thumbnail(name) {
  const fills = { x: "#1f2328", o: COLORS[name], d: "#57606a", w: "#ffffff" };
  const rects = [...SPRITES[name]].map((p, i) => fills[p] ? `<rect x="${i % 14}" y="${Math.floor(i / 14)}" width="1" height="1" fill="${fills[p]}"/>` : "");
  return `<svg viewBox="0 0 14 10" aria-hidden="true">${rects.join("")}</svg>`;
}

for (const [key, values] of Object.entries(OPTIONS)) {
  for (const value of values) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.value = value;
    if (key === "species") button.insertAdjacentHTML("beforeend", thumbnail(value));
    button.append(({ tophat: "top hat", partyhat: "party hat" })[value] || value);
    button.addEventListener("click", () => set(key, value));
    $(key).append(button);
  }
}

$("preview").addEventListener("load", () => {
  $("preview").hidden = false;
  $("preview").classList.remove("loading");
  $("status").textContent = "";
});
$("preview").addEventListener("error", () => {
  $("preview").hidden = true;
  $("retry").hidden = false;
  $("status").textContent = "Couldn't load the pet. Check the username or try again in a few minutes.";
});
$("retry").addEventListener("click", () => { $("preview").removeAttribute("src"); refresh(0); });
$("demo").addEventListener("click", () => set("user", "octocat"));
$("user").addEventListener("input", (e) => set("user", e.target.value.trim()));
$("name").addEventListener("input", (e) => set("name", e.target.value));
$("color").addEventListener("input", (e) => set("color", e.target.value.slice(1)));
$("defaultColor").addEventListener("click", () => set("color", ""));
$("stats").addEventListener("change", (e) => set("stats", e.target.checked ? "on" : "off"));
$("reset").addEventListener("click", () => { Object.assign(state, DEFAULTS, { user: state.user }); refresh(); });
$("face").addEventListener("change", (e) => set("face", e.target.checked ? "on" : "off"));
for (const tab of $("tabs").children) {
  tab.addEventListener("click", () => {
    for (const other of $("tabs").children) {
      other.setAttribute("aria-pressed", other === tab);
      $(`page-${other.dataset.tab}`).hidden = other !== tab;
    }
  });
}
$("random").addEventListener("click", () => {
  for (const [key, values] of Object.entries(OPTIONS)) state[key] = values[Math.floor(Math.random() * values.length)];
  refresh();
});
for (const tab of $("formats").children) {
  tab.addEventListener("click", () => {
    format = tab.dataset.format;
    for (const other of $("formats").children) other.setAttribute("aria-pressed", other === tab);
    renderCode();
  });
}
$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("code").value);
    $("copy").textContent = "Copied ✓";
  } catch {
    $("code").select();
    $("copy").textContent = "Press Ctrl+C";
  }
  setTimeout(() => { $("copy").textContent = "Copy code"; }, 1500);
});

// extra options: auto pet, battle, visibility
(() => {
  const names = ["name", "mood", "level", "xp", "streak", "week", "achievements", "progress", "effects", "season"];
  const box = document.createElement("div");
  box.className = "extras";
  box.innerHTML = '<label class="check"><input type="checkbox" id="auto"> Pet from my top language</label>'
    + '<label>Battle with<input id="vs" maxlength="39" placeholder="their username"></label><details><summary>Choose what the card shows</summary><div>'
    + names.map((n) => `<label class="check"><input type="checkbox" data-hide="${n}" checked> ${n}</label>`).join("") + "</div></details>";
  $("stats").closest("label").after(box);
  box.addEventListener("change", () => {
    if ($("auto").checked) state.species = "auto";
    else if (state.species === "auto") state.species = "cat";
    state.vs = $("vs").value.trim();
    state.hide = [...box.querySelectorAll("[data-hide]")].filter((i) => !i.checked).map((i) => i.dataset.hide).join(",");
    refresh();
  });
})();

load();
const editor = createEditor(/^[.xodw]{140}$/.test(state.pet) ? state.pet : SPRITES.cat, (code) => {
  if (state.species === "custom") set("pet", code);
});
for (const name of Object.keys(SPRITES)) $("template").add(new Option(name, name));
$("template").addEventListener("change", (e) => {
  if (e.target.value) editor.load(SPRITES[e.target.value]);
  e.target.value = "";
});
$("use").addEventListener("click", () => {
  state.species = "custom";
  set("pet", editor.code());
});
refresh();
