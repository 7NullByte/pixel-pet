// Builder texts. The keys are the English strings used in the page.
const PL = {
  "A pet for your GitHub profile that grows with your activity.": "Zwierzak na Twój profil GitHub, który rośnie razem z Twoją aktywnością.",
  "Your GitHub username": "Twoja nazwa użytkownika GitHub",
  "Surprise me": "Wylosuj", "Reset look": "Przywróć wygląd", "Try with octocat": "Sprawdź na octocat", "Try again": "Spróbuj ponownie",
  "Preview stage": "Etap", "Preview mood": "Nastrój", "My real pet": "Mój zwierzak",
  "egg": "jajko", "baby": "maluch", "adult": "dorosły", "legend": "legenda",
  "excited": "zachwycony", "happy": "szczęśliwy", "ok": "spokojny", "bored": "znudzony", "sad": "smutny", "sleep": "śpi",
  "Add it to your profile": "Dodaj do swojego profilu", "Link": "Link", "Copy code": "Kopiuj kod", "Copied ✓": "Skopiowano ✓",
  "Press Ctrl+C": "Naciśnij Ctrl+C", "Download SVG": "Pobierz SVG",
  "Paste it into the README of the repository named like your username.": "Wklej w README repozytorium o takiej samej nazwie jak Twój login.",
  "Your code appears here once you enter a username.": "Kod pojawi się po wpisaniu nazwy użytkownika.",
  "Pets": "Zwierzaki", "Style": "Styl", "Draw your own": "Narysuj własnego",
  "Pet name": "Imię zwierzaka", "Theme": "Motyw", "Accessory": "Dodatek", "Pet color": "Kolor zwierzaka", "Default color": "Domyślny kolor",
  "Card language": "Język karty", "Show level and stats": "Pokaż poziom i statystyki",
  "Pet from my top language": "Zwierzak według mojego głównego języka", "Battle with": "Pojedynek z", "their username": "jego login",
  "Choose what the card shows": "Wybierz, co pokazuje karta",
  "name": "imię", "mood": "nastrój", "level": "poziom", "xp": "XP", "streak": "seria", "week": "tydzień",
  "achievements": "osiągnięcia", "progress": "postęp", "effects": "efekty", "season": "pora roku",
  "Pick a brush and drag across the grid, then press “Use my pet”.": "Wybierz pędzel, przeciągnij po siatce i kliknij „Użyj mojego”.",
  "Mirror": "Lustro", "Fill": "Wypełnij", "Undo": "Cofnij", "Clear": "Wyczyść", "Start from…": "Zacznij od…",
  "Add animated eyes and mouth": "Dodaj animowane oczy i buzię", "Use my pet": "Użyj mojego",
  "Body": "Ciało", "Outline": "Kontur", "Detail": "Detal", "White": "Biały", "Eraser": "Gumka",
  "Free and open source under the MIT license. No login needed.": "Darmowe i otwarte (licencja MIT). Bez logowania.",
  "Loading your pet…": "Ładuję zwierzaka…", "Usernames use only letters, numbers and hyphens.": "Login może mieć tylko litery, cyfry i myślniki.",
  "Couldn't load the pet. Check the username or try again in a few minutes.": "Nie udało się wczytać zwierzaka. Sprawdź login lub spróbuj za kilka minut.",
  "cat": "kot", "dog": "pies", "fox": "lis", "panda": "panda", "frog": "żaba", "blob": "glut", "ghost": "duch", "robot": "robot",
  "rabbit": "królik", "penguin": "pingwin", "owl": "sowa", "dragon": "smok", "bear": "miś", "pig": "świnka", "koala": "koala",
  "mouse": "mysz", "lion": "lew", "unicorn": "jednorożec", "alien": "kosmita", "hamster": "chomik", "duck": "kaczka",
  "cow": "krowa", "monkey": "małpka", "bee": "pszczoła", "turtle": "żółw", "octopus": "ośmiornica",
  "dark": "ciemny", "light": "jasny", "neon": "neon", "ocean": "ocean", "forest": "las", "transparent": "przezroczysty",
  "sunset": "zachód", "candy": "cukierkowy", "retro": "retro",
  "auto": "auto", "none": "brak", "bow": "muszka", "crown": "korona", "glasses": "okulary", "tophat": "cylinder",
  "headphones": "słuchawki", "flower": "kwiatek", "halo": "aureola", "scarf": "szalik", "partyhat": "czapka imprezowa",
  "cap": "czapka", "monocle": "monokl", "wizard": "czarodziej", "santa": "mikołaj", "shades": "ciemne okulary", "eyepatch": "opaska pirata",
};
const EN_LABELS = { tophat: "top hat", partyhat: "party hat", ok: "calm", sleep: "sleeping", xp: "XP" };

let uiLang = navigator.language.startsWith("pl") ? "pl" : "en";
try { uiLang = localStorage.getItem("pixel-pet-ui") || uiLang; } catch {}

const t = (key) => (uiLang === "pl" ? PL[key] : EN_LABELS[key]) || key;

function translate() {
  document.documentElement.lang = uiLang;
  for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = t(el.dataset.i18n);
  for (const el of document.querySelectorAll("[data-i18n-placeholder]")) el.placeholder = t(el.dataset.i18nPlaceholder);
}
