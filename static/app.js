// static/app.js
let score = 0;
const seen = new Set();
let secs = 60;
let tick;

const $ = (sel) => document.querySelector(sel);
function setText(sel, v) { $(sel).textContent = v; }
function msg(t, cls="") { const m=$("#msg"); m.className=cls; m.textContent=t; }

async function checkWord(word) {
  const r = await axios.get("/check-word", { params: { word } });
  return r.data.result; // "ok" | "not-on-board" | "not-a-word"
}

async function endGame() {
  clearInterval(tick);
  $("#guess").disabled = true;
  $("#submit-btn").disabled = true;
  $("#end-btn").disabled = true;

  try {
    const r = await axios.post("/post-score", { score });
    const { brokeRecord, highscore, nplays } = r.data;
    msg(brokeRecord ? `new record: ${highscore}` : `final score: ${score}`, "final");
  } catch {
    msg("couldn't save score", "error");
  }
}

function startTimer() {
  tick = setInterval(() => {
    secs -= 1;
    setText("#timer", secs);
    if (secs <= 0) endGame();
  }, 1000);
}

window.addEventListener("DOMContentLoaded", () => {
  startTimer();
  $("#end-btn").addEventListener("click", endGame);

  $("#guess-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = $("#guess");
    const word = (input.value || "").trim().toLowerCase();
    if (!word) return;

    if (seen.has(word)) { msg(`already used "${word}"`, "dupe"); input.value=""; return; }

    try {
      const result = await checkWord(word);
      if (result === "ok") {
        seen.add(word);
        score += word.length;
        setText("#score", score);
        const li = document.createElement("li"); li.textContent = word; $("#words").prepend(li);
        msg(`+${word.length}`, "ok");
      } else if (result === "not-on-board") {
        msg("not on board", "warn");
      } else {
        msg("not a word", "warn");
      }
    } catch {
      msg("error checking word", "error");
    }
    input.value = ""; input.focus();
  });
});
