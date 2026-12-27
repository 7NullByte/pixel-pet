const OPTIONS = {
  species: ["cat", "dog", "fox", "panda", "frog", "blob", "ghost", "robot", "rabbit", "penguin", "owl", "dragon",
    "bear", "pig", "koala", "mouse", "lion", "unicorn", "alien", "hamster", "duck", "cow", "monkey", "bee", "turtle", "octopus"],
  theme: ["dark", "light", "neon", "ocean", "forest", "transparent", "sunset", "candy", "retro"],
  accessory: ["auto", "none", "bow", "crown", "glasses", "tophat",
    "headphones", "flower", "halo", "scarf", "partyhat", "cap", "monocle", "wizard", "santa", "shades", "eyepatch"],
  lang: ["en", "pl"],
};
const DEFAULTS = { user: "", name: "", species: "cat", theme: "dark", accessory: "auto", color: "", stats: "on", pet: "", face: "on", hide: "", vs: "", lang: uiLang };
const STORAGE = "pixel-pet";
const view = { stage: "", mood: "happy" }; // preview only, never part of the code
const $ = (id) => document.getElementById(id);
const state = { ...DEFAULTS };
let format = "markdown";
let timer;

// Settings live in localStorage, so the address bar stays clean.
// Old links with "#user=…" are still read once and then removed from the address.
function load() {
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(STORAGE)) || {}; } catch {}
  if (location.hash) saved = Object.fromEntries(new URLSearchParams(location.hash.slice(1)));
  for (const key of Object.keys(DEFAULTS)) {
    const value = saved[key];
    if (typeof value !== "string") continue;
    if (!OPTIONS[key] || OPTIONS[key].includes(value) || (key === "species" && (value === "custom" || value === "auto"))) state[key] = value;
  }
  cleanAddress();
}

function cleanAddress() {
  if (location.hash) history.replaceState(null, "", location.pathname + location.search);
}

function save() {
  try { localStorage.setItem(STORAGE, JSON.stringify(state)); } catch {}
}

function buildUrl() {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(state)) {
    if (state.species !== "custom" && (key === "pet" || key === "face")) continue;
    const standard = key === "lang" ? "en" : DEFAULTS[key]; // the server default is English
    if (value && (key === "user" || key === "species" || value !== standard)) params.set(key, value);
  }
  return `${location.origin}/api/pet?${params}`;
}

// What the preview shows: the real card, or a sample when a stage is picked or there is no username yet.
function previewUrl() {
  if (state.user && !view.stage) return buildUrl();
  const url = new URL(buildUrl());
  url.searchParams.delete("user");
  url.searchParams.delete("vs");
  url.searchParams.set("demo", view.stage || "adult");
  url.searchParams.set("mood", view.mood);
  return url.href;
}

const validUser = () => /^[A-Za-z0-9-]{1,39}$/.test(state.user);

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
  const ready = validUser();
  $("code").value = ready ? snippets[format] : "";
  $("copy").disabled = !ready;
  $("download").disabled = !ready;
  return ready;
}

function refresh(delay = 150) {
  sync();
  save();
  renderCode();
  clearTimeout(timer);
  const img = $("preview");
  $("demo").hidden = !!state.user;
  $("retry").hidden = true;
  $("mood").disabled = !!state.user && !view.stage;
  if (state.user && !validUser() && !view.stage) {
    img.hidden = true;
    img.removeAttribute("src");
    $("status").textContent = t("Usernames use only letters, numbers and hyphens.");
    return;
  }
  // keep the old pet on screen, dimmed, until the new one arrives
  img.classList.add("loading");
  if (img.hidden) $("status").textContent = t("Loading your pet…");
  timer = setTimeout(() => {
    const url = previewUrl();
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
    const label = document.createElement("span");
    if (key === "lang") label.textContent = value === "pl" ? "Polski" : "English";
    else { label.dataset.i18n = value; label.textContent = t(value); }
    button.append(label);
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
  $("status").textContent = t("Couldn't load the pet. Check the username or try again in a few minutes.");
});
$("retry").addEventListener("click", () => { $("preview").removeAttribute("src"); refresh(0); });
$("demo").addEventListener("click", () => set("user", "octocat"));
$("user").addEventListener("input", (e) => set("user", e.target.value.trim()));
$("name").addEventListener("input", (e) => set("name", e.target.value));
$("color").addEventListener("input", (e) => set("color", e.target.value.slice(1)));
$("defaultColor").addEventListener("click", () => set("color", ""));
$("stats").addEventListener("change", (e) => set("stats", e.target.checked ? "on" : "off"));
$("reset").addEventListener("click", () => { Object.assign(state, DEFAULTS, { user: state.user, lang: state.lang }); view.stage = ""; $("stage").value = ""; refresh(); });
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
  for (const [key, values] of Object.entries(OPTIONS)) if (key !== "lang") state[key] = values[Math.floor(Math.random() * values.length)];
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
    $("copy").textContent = t("Copied ✓");
  } catch {
    $("code").select();
    $("copy").textContent = t("Press Ctrl+C");
  }
  setTimeout(() => { $("copy").textContent = t("Copy code"); }, 1500);
});

// extra options: auto pet, battle, visibility
(() => {
  const names = ["name", "mood", "level", "xp", "streak", "week", "achievements", "progress", "effects", "season"];
  const box = document.createElement("div");
  box.className = "extras";
  box.innerHTML = '<label class="check"><input type="checkbox" id="auto"> <span data-i18n="Pet from my top language">Pet from my top language</span></label>'
    + '<label><span data-i18n="Battle with">Battle with</span><input id="vs" maxlength="39" placeholder="their username" data-i18n-placeholder="their username"></label><details><summary data-i18n="Choose what the card shows">Choose what the card shows</summary><div>'
    + names.map((n) => `<label class="check"><input type="checkbox" data-hide="${n}" checked> <span data-i18n="${n}">${n}</span></label>`).join("") + "</div></details>";
  $("stats").closest("label").after(box);
  box.addEventListener("change", () => {
    if ($("auto").checked) state.species = "auto";
    else if (state.species === "auto") state.species = "cat";
    state.vs = $("vs").value.trim();
    state.hide = [...box.querySelectorAll("[data-hide]")].filter((i) => !i.checked).map((i) => i.dataset.hide).join(",");
    refresh();
  });
})();

for (const [id, values] of [["stage", ["", "egg", "baby", "adult", "legend"]], ["mood", ["excited", "happy", "ok", "bored", "sad", "sleep"]]]) {
  for (const value of values) {
    const option = new Option(value, value);
    option.dataset.i18n = value || "My real pet";
    $(id).add(option);
  }
  $(id).value = view[id];
  $(id).addEventListener("change", (e) => { view[id] = e.target.value; refresh(0); });
}

$("download").addEventListener("click", async () => {
  try {
    const response = await fetch(buildUrl());
    if (!response.ok) throw new Error(response.status);
    const link = document.createElement("a");
    link.href = URL.createObjectURL(await response.blob());
    link.download = `pixel-pet-${state.user}.svg`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  } catch {
    $("status").textContent = t("Couldn't load the pet. Check the username or try again in a few minutes.");
  }
});

function setUiText() {
  translate();
  $("ui").textContent = uiLang === "pl" ? "EN" : "PL";
  $("ui").setAttribute("aria-label", uiLang === "pl" ? "Switch to English" : "Przełącz na polski");
}
$("ui").addEventListener("click", () => {
  const followed = state.lang === uiLang;
  uiLang = uiLang === "pl" ? "en" : "pl";
  DEFAULTS.lang = uiLang;
  if (followed) state.lang = uiLang;
  try { localStorage.setItem("pixel-pet-ui", uiLang); } catch {}
  setUiText();
  refresh(0);
});
addEventListener("hashchange", () => { if (location.hash) { load(); refresh(); } });

load();
const editor = createEditor(/^[.xodw]{140}$/.test(state.pet) ? state.pet : SPRITES.cat, (code) => {
  if (state.species === "custom") set("pet", code);
});
for (const name of Object.keys(SPRITES)) {
  const option = new Option(name, name);
  option.dataset.i18n = name;
  $("template").add(option);
}
$("template").addEventListener("change", (e) => {
  if (e.target.value) editor.load(SPRITES[e.target.value]);
  e.target.value = "";
});
$("use").addEventListener("click", () => {
  state.species = "custom";
  set("pet", editor.code());
});
setUiText();
refresh();
