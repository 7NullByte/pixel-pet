(() => {
  const $ = (id) => document.getElementById(id);
  const KEY = "pixel-pet-life-v1";
  const today = () => new Date().toISOString().slice(0, 10);
  const clamp = (n) => Math.max(0, Math.min(100, Math.round(n)));
  const seed = (s) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7);
  const personalities = ["Curious", "Playful", "Shy", "Brave", "Gentle", "Mischievous"];
  const questDefs = [
    { id: "feed", label: "Feed your pet", goal: 1 },
    { id: "play", label: "Play together", goal: 1 },
    { id: "care", label: "Give 3 caring interactions", goal: 3 },
    { id: "visit", label: "Visit the world", goal: 1 },
  ];
  let login = "";
  let state = null;
  let initialized = false;

  function fresh(name) {
    return {
      name, day: today(), happiness: 55, energy: 70, xp: 0, totalActions: 0,
      counts: { feed: 0, play: 0, pet: 0, sleep: 0, care: 0, visit: 0 },
      quests: {}, achievements: [], lastSeen: Date.now()
    };
  }
  function load(name) {
    let saved;
    try { saved = JSON.parse(localStorage.getItem(KEY) || "null"); } catch {}
    if (!saved || saved.name !== name || typeof saved !== "object") saved = fresh(name);
    const previous = saved.lastSeen || Date.now();
    const awayHours = Math.max(0, (Date.now() - previous) / 3600000);
    // Gentle, capped offline decay; no penalties for long absences.
    if (awayHours >= 1) {
      saved.happiness = clamp((saved.happiness ?? 55) - Math.min(8, Math.floor(awayHours / 6)));
      saved.energy = clamp((saved.energy ?? 70) + Math.min(15, Math.floor(awayHours / 3)));
      saved.offlineMessage = `While you were away, your pet rested for ${Math.min(24, Math.floor(awayHours))}h.`;
    }
    if (saved.day !== today()) {
      saved.day = today();
      saved.quests = {};
      saved.counts = { feed: 0, play: 0, pet: 0, sleep: 0, care: 0, visit: 0 };
    }
    saved.lastSeen = Date.now();
    return saved;
  }
  function save() {
    state.lastSeen = Date.now();
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch {}
  }
  function addAchievement(id, label) {
    if (state.achievements.includes(id)) return;
    state.achievements.push(id);
    state.notice = `Achievement unlocked: ${label}!`;
  }
  function render() {
    if (!state || !$("pet-panel")) return;
    const h = clamp(state.happiness), e = clamp(state.energy);
    $("pet-panel").hidden = false;
    $("pet-heading").textContent = `${state.name}'s care`;
    $("pet-personality").textContent = `Personality: ${personalities[seed(login) % personalities.length]} · Care XP: ${state.xp}`;
    $("happy-value").textContent = h; $("happy-meter").style.width = `${h}%`;
    $("energy-value").textContent = e; $("energy-meter").style.width = `${e}%`;
    $("pet-notice").textContent = state.notice || "";
    $("pet-offline").textContent = state.offlineMessage || "";
    $("pet-quests").replaceChildren(...questDefs.map((q) => {
      const done = (state.quests[q.id] || 0) >= q.goal;
      const el = document.createElement("div");
      el.className = "quest" + (done ? " done" : "");
      el.textContent = `${done ? "✓" : "□"} ${q.label} (${Math.min(q.goal, state.quests[q.id] || 0)}/${q.goal})`;
      return el;
    }));
    $("pet-achievements").textContent = state.achievements.length
      ? state.achievements.map((x) => ({ first: "First steps", cared: "Dedicated caretaker", joyful: "Joyful companion", explorer: "World explorer", "daily-complete": "Daily champion" }[x] || x)).join(" · ")
      : "No achievements yet — start spending time together!";
    document.querySelectorAll("[data-care]").forEach((b) => {
      b.disabled = b.dataset.care === "play" && e < 12;
    });
  }
  function questProgress(id, amount = 1) {
    state.quests[id] = Math.min(questDefs.find((q) => q.id === id).goal, (state.quests[id] || 0) + amount);
    if (questDefs.every((q) => (state.quests[q.id] || 0) >= q.goal)) addAchievement("daily-complete", "Daily champion");
  }
  function act(kind) {
    if (!state) return;
    const effects = {
      feed: [8, -2, 10, "Yum! Your pet enjoyed the snack."],
      play: [14, -15, 15, "That was fun! Your pet is a little tired."],
      pet: [10, 3, 5, "Your pet feels cared for."],
      sleep: [2, 22, 8, "A little rest goes a long way."]
    }[kind];
    if (!effects) return;
    if (kind === "play" && state.energy < 12) {
      state.notice = "Your pet needs some rest before playing.";
      return render();
    }
    state.happiness = clamp(state.happiness + effects[0]);
    state.energy = clamp(state.energy + effects[1]);
    state.xp += effects[2];
    state.totalActions++;
    state.counts[kind]++;
    state.counts.care++;
    state.notice = effects[3];
    questProgress(kind);
    questProgress("care");
    if (state.totalActions === 1) addAchievement("first", "First steps");
    if (state.totalActions >= 10) addAchievement("cared", "Dedicated caretaker");
    if (state.happiness >= 90) addAchievement("joyful", "Joyful companion");
    save(); render();
    window.dispatchEvent(new CustomEvent("pixelpet:emote", { detail: kind }));
  }
  window.PixelPetLife = {
    init(name) {
      if (!name || initialized) return;
      initialized = true;
      login = name;
      state = load(name);
      if (!state.quests.visit) questProgress("visit");
      save(); render();
      document.querySelectorAll("[data-care]").forEach((b) => {
        b.addEventListener("click", () => act(b.dataset.care));
      });
    },
    visit() {
      if (!state) return;
      state.counts.visit++;
      questProgress("visit");
      if (state.counts.visit >= 5) addAchievement("explorer", "World explorer");
      save(); render();
    }
  };
})();