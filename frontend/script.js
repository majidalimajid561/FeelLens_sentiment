/* =========================================================
   FeelLens — frontend logic for the FastAPI emotion model
   ========================================================= */

// If you serve this page from FastAPI itself, change this to "/prediction"
const API_URL = "http://127.0.0.1:8000/prediction";
const TIMEOUT_MS = 30000; // the first prediction can be slow while TensorFlow warms up

// ---- Elements ----
const body = document.body;
const form = document.getElementById("emotionForm");
const input = document.getElementById("textInput");
const charCount = document.getElementById("charCount");
const inputError = document.getElementById("inputError");
const detectBtn = document.getElementById("detectBtn");

const viewInput = document.getElementById("viewInput");
const viewResult = document.getElementById("viewResult");

const resultEmoji = document.getElementById("resultEmoji");
const emotionName = document.getElementById("emotionName");
const emotionDesc = document.getElementById("emotionDesc");
const ringFill = document.getElementById("ringFill");
const confPct = document.getElementById("confPct");
const confLevel = document.getElementById("confLevel");
const confNote = document.getElementById("confNote");
const quoteText = document.getElementById("quoteText");
const emojiRain = document.getElementById("emojiRain");

// ---- Emotion metadata (labels match your model) ----
const EMOTIONS = {
  joy:      { label: "Joy",      emoji: "☺️", desc: "Your words radiate happiness and positivity." },
  sadness:  { label: "Sadness",  emoji: "😓", desc: "Your words carry a note of sorrow or sadness." },
  love:     { label: "Love",     emoji: "😍", desc: "Your words express warmth, affection and care." },
  anger:    { label: "Anger",    emoji: "😤", desc: "Your words sound frustrated or angry." },
  fear:     { label: "Fear",     emoji: "😱", desc: "Your words convey worry, anxiety or fear." },
  surprise: { label: "Surprise", emoji: "🫢", desc: "Your words express astonishment or the unexpected." },
};

// ---- View switching ----
function showView(target) {
  const current = document.querySelector(".view.is-active");
  if (!current || current === target) return;

  current.classList.add("is-leaving");
  setTimeout(() => {
    current.classList.remove("is-active", "is-leaving");
    current.hidden = true;
    target.hidden = false;
    target.classList.add("is-active");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, 280);
}

// ---- Input helpers ----
function updateCount() {
  charCount.textContent = input.value.length;
}
input.addEventListener("input", () => {
  updateCount();
  hideError();
});

input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
    e.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    input.value = chip.dataset.text;
    updateCount();
    hideError();
    input.focus();
  });
});

function showError(message) {
  inputError.textContent = message;
  inputError.hidden = false;
}
function hideError() {
  inputError.hidden = true;
}
function shake() {
  input.classList.remove("shake");
  void input.offsetWidth; // restart animation
  input.classList.add("shake");
}

function checkText(text) {
  if (!text) return "Please write something first, then press Detect emotion.";
  // Your backend keeps only a-z letters, so text without English letters would become empty.
  if (!/[a-zA-Z]/.test(text)) return "Please include some English words. Numbers and symbols alone can't be analysed.";
  return "";
}

function setLoading(isLoading) {
  detectBtn.classList.toggle("is-loading", isLoading);
  detectBtn.disabled = isLoading;
  input.disabled = isLoading;
}

// ---- API ----
async function requestEmotion(text) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  try {
    const res = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
      signal: controller.signal,
    });

    if (!res.ok) {
      let detail = "";
      try {
        const data = await res.json();
        if (Array.isArray(data.detail)) {
          detail = data.detail.map((d) => d.msg).join("; ");
        } else if (data.detail) {
          detail = String(data.detail);
        }
      } catch (_) { /* response was not JSON */ }

      if (res.status === 503) {
        throw new Error("The model is still loading. Please wait a few seconds and try again.");
      }
      throw new Error(detail || `The server responded with status ${res.status}.`);
    }
    return await res.json();
  } catch (err) {
    if (err.name === "AbortError") {
      throw new Error("The request took too long. Check that your API is running and try again.");
    }
    if (err instanceof TypeError) {
      throw new Error("Could not reach the API. Make sure FastAPI is running at " + API_URL + ".");
    }
    throw err;
  } finally {
    clearTimeout(timer);
  }
}

// ---- Result rendering ----
function countUp(el, to, duration = 1200) {
  const start = performance.now();
  const step = (now) => {
    const t = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - t, 3);
    el.textContent = Math.round(to * eased);
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function rainEmoji(emoji) {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  emojiRain.innerHTML = "";
  const total = 18;
  for (let i = 0; i < total; i++) {
    const el = document.createElement("span");
    el.className = "drop";
    el.textContent = emoji;
    el.style.left = Math.random() * 100 + "vw";
    el.style.fontSize = 18 + Math.random() * 30 + "px";
    el.style.setProperty("--dur", 3.6 + Math.random() * 3 + "s");
    el.style.setProperty("--rot", (Math.random() * 120 - 60).toFixed(0) + "deg");
    el.style.animationDelay = Math.random() * 1.4 + "s";
    emojiRain.appendChild(el);
  }
  setTimeout(() => (emojiRain.innerHTML = ""), 8000);
}

function confidenceInfo(pct) {
  if (pct >= 75) return { level: "High confidence", note: "The model is quite sure about this one." };
  if (pct >= 50) return { level: "Moderate confidence", note: "The model leans this way, but other emotions may also be present." };
  return { level: "Low confidence", note: "The model isn't very sure. This sentence may carry mixed feelings." };
}

function renderResult(data, originalText) {
  const key = String(data.predict_emotion || "").toLowerCase();
  const meta = EMOTIONS[key];

  let conf = Number(data.confidence);
  if (!Number.isFinite(conf)) throw new Error("The API response did not include a valid confidence value.");
  if (conf > 1) conf = conf / 100; // tolerate 0–100 just in case
  conf = Math.min(Math.max(conf, 0), 1);
  const pct = Math.round(conf * 100);

  // theme + text
  body.dataset.emotion = meta ? key : "neutral";
  resultEmoji.textContent = data.emoji || (meta && meta.emoji) || "🙂";
  emotionName.textContent = meta ? meta.label : key.charAt(0).toUpperCase() + key.slice(1);
  emotionDesc.textContent = meta ? meta.desc : "";
  quoteText.textContent = data.text || originalText;

  const info = confidenceInfo(pct);
  confLevel.textContent = info.level;
  confNote.textContent = info.note;

  // ring + number animation (reset first so it replays every time)
  ringFill.style.transition = "none";
  ringFill.style.strokeDasharray = "0 100";
  void ringFill.getBoundingClientRect();
  ringFill.style.transition = "";
  confPct.textContent = "0";

  showView(viewResult);

  setTimeout(() => {
    ringFill.style.strokeDasharray = `${pct} 100`;
    countUp(confPct, pct);
    rainEmoji(resultEmoji.textContent);
  }, 420);
}

// ---- Submit ----
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();

  const problem = checkText(text);
  if (problem) {
    showError(problem);
    shake();
    input.focus();
    return;
  }

  hideError();
  setLoading(true);

  try {
    const data = await requestEmotion(text);
    renderResult(data, text);
  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(false);
  }
});

// ---- Result actions ----
function backToInput(clear) {
  if (clear) {
    input.value = "";
    updateCount();
  }
  body.dataset.emotion = "neutral";
  emojiRain.innerHTML = "";
  showView(viewInput);
  setTimeout(() => input.focus(), 350);
}

document.getElementById("againBtn").addEventListener("click", () => backToInput(true));
document.getElementById("editBtn").addEventListener("click", () => backToInput(false));
document.getElementById("brandLink").addEventListener("click", (e) => {
  e.preventDefault();
  if (!viewInput.classList.contains("is-active")) backToInput(false);
});

updateCount();