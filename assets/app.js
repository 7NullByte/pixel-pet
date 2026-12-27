const OPTIONS = {
  species: ["cat", "dog", "fox", "panda", "frog", "blob", "ghost", "robot", "rabbit", "penguin", "owl", "dragon",
    "bear", "pig", "koala", "mouse", "lion", "unicorn", "alien", "hamster"],
  theme: ["dark", "light", "neon", "ocean", "forest", "transparent"],
  accessory: ["auto", "none", "bow", "crown", "glasses", "tophat",
    "headphones", "flower", "halo", "scarf", "partyhat", "cap", "monocle"],
};
const DEFAULTS = { user: "", name: "", species: "cat", theme: "dark", accessory: "auto", color: "", stats: "on" };
const $ = (id) => document.getElementById(id);
const state = { ...DEFAULTS };
let format = "markdown";
let timer;

function load() {
  const saved = new URLSearchParams(location.hash.slice(1));
  for (const key of Object.keys(DEFAULTS)) {
    const value = saved.get(key);
    if (value !== null && (!OPTIONS[key] || OPTIONS[key].includes(value))) state[key] = value;
  }
}

function buildUrl() {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(state)) {
    if (value && (key === "user" || key === "species" || value !== DEFAULTS[key])) params.set(key, value);
  }
  return `${location.origin}/api/pet?${params}`;
}

function sync() {
  for (const key of ["user", "name"]) $(key).value = state[key];
  for (const key of Object.keys(OPTIONS)) {
    for (const button of $(key).children) button.setAttribute("aria-pressed", button.dataset.value === state[key]);
  }
  $("color").value = state.color ? `#${state.color}` : "#f4a259";
  $("defaultColor").disabled = !state.color;
  $("stats").checked = state.stats === "on";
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

function refresh() {
  sync();
  history.replaceState(null, "", "#" + new URLSearchParams(state));
  const ready = renderCode();
  clearTimeout(timer);
  $("preview").hidden = true;
  $("status").textContent = ready ? "Loading your pet…" : "Type your GitHub username to meet your pet.";
  if (ready) timer = setTimeout(() => { $("preview").src = buildUrl(); }, 500);
}

function set(key, value) {
  state[key] = value;
  refresh();
}

for (const [key, values] of Object.entries(OPTIONS)) {
  for (const value of values) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.value = value;
    if (key === "species") {
      const picture = document.createElement("span");
      picture.style.setProperty("--img", `url(/examples/pet-${value}.svg)`);
      button.append(picture);
    }
    button.append(({ tophat: "top hat", partyhat: "party hat" })[value] || value);
    button.addEventListener("click", () => set(key, value));
    $(key).append(button);
  }
}

$("preview").addEventListener("load", () => {
  $("preview").hidden = false;
  $("status").textContent = "";
});
$("preview").addEventListener("error", () => {
  $("status").textContent = "Couldn't load the pet. Check the username or try again in a few minutes.";
});
$("user").addEventListener("input", (e) => set("user", e.target.value.trim()));
$("name").addEventListener("input", (e) => set("name", e.target.value));
$("color").addEventListener("input", (e) => set("color", e.target.value.slice(1)));
$("defaultColor").addEventListener("click", () => set("color", ""));
$("stats").addEventListener("change", (e) => set("stats", e.target.checked ? "on" : "off"));
$("reset").addEventListener("click", () => { Object.assign(state, DEFAULTS, { user: state.user }); refresh(); });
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
    $("copy").textContent = "Copied";
  } catch {
    $("code").select();
    $("copy").textContent = "Press Ctrl+C";
  }
  setTimeout(() => { $("copy").textContent = "Copy code"; }, 1500);
});

load();
refresh();
