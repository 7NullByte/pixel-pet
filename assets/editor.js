const PALETTE = { o: ["Body", "#f4a259"], x: ["Outline", "#1f2328"], d: ["Detail", "#57606a"], w: ["White", "#ffffff"], ".": ["Eraser", "#0d1117"] };

function createEditor(initial, onChange) {
  const grid = document.getElementById("grid");
  let pixels = [...initial], brush = "o", mirror = true, fill = false, history = [];

  const draw = () => pixels.forEach((p, i) => { grid.children[i].style.background = PALETTE[p][1]; });
  const remember = () => { history.push([...pixels]); if (history.length > 50) history.shift(); };

  function flood(i, from) {
    if (i < 0 || i >= 140 || pixels[i] !== from || from === brush) return;
    pixels[i] = brush;
    flood(i - 14, from);
    flood(i + 14, from);
    if (i % 14) flood(i - 1, from);
    if (i % 14 < 13) flood(i + 1, from);
  }

  function paint(i) {
    const spots = mirror ? [i, i - (i % 14) + 13 - (i % 14)] : [i];
    for (const spot of spots) {
      if (fill) flood(spot, pixels[spot]);
      else pixels[spot] = brush;
    }
    draw();
    onChange(pixels.join(""));
  }

  for (let i = 0; i < 140; i++) {
    const cell = document.createElement("button");
    cell.type = "button";
    cell.setAttribute("aria-label", `Row ${Math.floor(i / 14) + 1}, column ${(i % 14) + 1}`);
    cell.addEventListener("pointerdown", (e) => { e.preventDefault(); cell.releasePointerCapture(e.pointerId); remember(); paint(i); });
    cell.addEventListener("pointerenter", (e) => { if (e.buttons === 1 && !fill) paint(i); });
    cell.addEventListener("click", (e) => { if (e.detail === 0) { remember(); paint(i); } });
    grid.append(cell);
  }

  for (const [key, [label, color]] of Object.entries(PALETTE)) {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-pressed", key === brush);
    button.innerHTML = `<span class="swatch" style="background:${color}"></span><span data-i18n="${label}">${label}</span>`;
    button.addEventListener("click", () => {
      brush = key;
      for (const other of button.parentElement.children) other.setAttribute("aria-pressed", other === button);
    });
    document.getElementById("brushes").append(button);
  }

  const toggle = (id, flip) => document.getElementById(id).addEventListener("click", (e) => e.currentTarget.setAttribute("aria-pressed", flip()));
  toggle("mirror", () => (mirror = !mirror));
  toggle("fill", () => (fill = !fill));
  const replace = (next) => { pixels = [...next]; draw(); onChange(pixels.join("")); };
  document.getElementById("undo").addEventListener("click", () => { if (history.length) replace(history.pop()); });
  document.getElementById("clear").addEventListener("click", () => { remember(); replace(".".repeat(140)); });
  draw();
  return { load: (code) => { remember(); replace(code); }, code: () => pixels.join("") };
}
