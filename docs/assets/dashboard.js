const API_ENDPOINT = ""; // Set to a deployed Flask prediction URL to enable live analysis.

const genres = [
  ["Blues", "#5ee1d6"], ["Classical", "#66a8ff"], ["Country", "#a488fc"],
  ["Disco", "#d28af5"], ["Hip-hop", "#f08eb0"], ["Jazz", "#f5b65b"],
  ["Metal", "#c6d879"], ["Pop", "#64c89a"], ["Reggae", "#5ea6bd"], ["Rock", "#8290e9"]
];
const recalls = [
  ["Blues", 55], ["Classical", 95], ["Country", 65], ["Disco", 55],
  ["Hip-hop", 75], ["Jazz", 85], ["Metal", 85], ["Pop", 80], ["Reggae", 50], ["Rock", 40]
];

const legend = document.getElementById("genreLegend");
genres.forEach(([name, color]) => {
  const item = document.createElement("div");
  item.innerHTML = `<i style="background:${color}"></i><span>${name}</span><b>10%</b>`;
  legend.append(item);
});

const recallChart = document.getElementById("recallChart");
recalls.forEach(([name, value]) => {
  const bar = document.createElement("div");
  bar.className = "recall-bar";
  bar.innerHTML = `<b>${value}%</b><i style="--value:${value}" title="${name}: ${value}% recall"></i><span>${name}</span>`;
  recallChart.append(bar);
});

const sidebar = document.getElementById("sidebar");
document.getElementById("menuButton").addEventListener("click", () => sidebar.classList.toggle("open"));
document.querySelectorAll(".nav-link").forEach(link => link.addEventListener("click", () => {
  document.querySelectorAll(".nav-link").forEach(item => item.classList.remove("active"));
  link.classList.add("active");
  sidebar.classList.remove("open");
}));

const fileInput = document.getElementById("audioFile");
const dropzone = document.getElementById("dropzone");
const audio = document.getElementById("audio");
const player = document.getElementById("player");
const analyzeButton = document.getElementById("analyzeButton");
const note = document.getElementById("showcaseNote");
let objectUrl = null;

async function drawWaveform(file) {
  const root = document.getElementById("waveform");
  root.replaceChildren();
  try {
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) throw new Error("Audio decoding is unavailable");
    const context = new AudioContextClass();
    const decoded = await context.decodeAudioData(await file.arrayBuffer());
    const samples = decoded.getChannelData(0);
    const bars = 58;
    const chunkSize = Math.max(1, Math.floor(samples.length / bars));
    for (let i = 0; i < bars; i++) {
      const start = i * chunkSize;
      const end = Math.min(samples.length, start + chunkSize);
      let energy = 0;
      for (let j = start; j < end; j++) energy += samples[j] * samples[j];
      const rms = end > start ? Math.sqrt(energy / (end - start)) : 0;
      const bar = document.createElement("i");
      bar.style.setProperty("--h", `${Math.max(8, Math.min(100, rms * 260))}%`);
      root.append(bar);
    }
    await context.close();
  } catch {
    root.textContent = "Waveform preview unavailable";
  }
}

function acceptFile(file) {
  if (!file) return;
  if (!file.name.toLowerCase().endsWith(".wav")) {
    note.textContent = "Please choose a WAV audio file.";
    return;
  }
  if (file.size > 20 * 1024 * 1024) {
    note.textContent = "This file is over the 20 MB upload limit.";
    return;
  }
  if (objectUrl) URL.revokeObjectURL(objectUrl);
  objectUrl = URL.createObjectURL(file);
  audio.src = objectUrl;
  document.getElementById("fileName").textContent = file.name;
  document.getElementById("fileMeta").textContent = `WAV · ${formatBytes(file.size)} · local preview`;
  drawWaveform(file);
  player.hidden = false;
  analyzeButton.disabled = false;
  analyzeButton.style.cursor = "pointer";
  analyzeButton.style.opacity = "1";
  note.textContent = API_ENDPOINT
    ? "Ready to send this WAV to the configured Flask API."
    : "Audio preview is local. Connect a Flask API URL in dashboard.js for a real prediction.";
}

function formatBytes(bytes) {
  return bytes < 1024 * 1024 ? `${(bytes / 1024).toFixed(0)} KB` : `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

fileInput.addEventListener("change", event => acceptFile(event.target.files[0]));
for (const name of ["dragenter", "dragover"]) dropzone.addEventListener(name, event => {
  event.preventDefault();
  dropzone.classList.add("dragging");
});
for (const name of ["dragleave", "drop"]) dropzone.addEventListener(name, event => {
  event.preventDefault();
  dropzone.classList.remove("dragging");
});
dropzone.addEventListener("drop", event => acceptFile(event.dataTransfer.files[0]));

const playButton = document.getElementById("playButton");
playButton.addEventListener("click", async () => {
  if (!audio.src) return;
  if (audio.paused) {
    try { await audio.play(); } catch { note.textContent = "Audio playback could not start in this browser."; }
  } else audio.pause();
});
audio.addEventListener("play", () => { playButton.textContent = "Ⅱ"; playButton.setAttribute("aria-label", "Pause audio"); });
audio.addEventListener("pause", () => { playButton.textContent = "▶"; playButton.setAttribute("aria-label", "Play audio"); });
audio.addEventListener("loadedmetadata", () => {
  const duration = Number.isFinite(audio.duration) ? `${Math.floor(audio.duration / 60)}:${String(Math.floor(audio.duration % 60)).padStart(2, "0")}` : "—";
  document.getElementById("fileMeta").textContent = `WAV · ${duration} · local preview`;
});

analyzeButton.addEventListener("click", async () => {
  if (!fileInput.files[0]) return;
  if (!API_ENDPOINT) {
    note.textContent = "No live prediction was made: this static showcase has no Flask API configured.";
    document.getElementById("api-info").scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  analyzeButton.disabled = true;
  analyzeButton.firstChild.textContent = "Analyzing… ";
  note.textContent = "Sending audio to the configured Flask API…";
  try {
    const body = new FormData();
    body.append("audio", fileInput.files[0]);
    const response = await fetch(API_ENDPOINT, { method: "POST", body });
    const result = await response.json();
    if (!response.ok || !result.prediction || !Array.isArray(result.top_genres)) throw new Error("Unexpected API response");
    renderPrediction(result, audio);
    note.textContent = "Prediction returned by the configured Flask API.";
  } catch {
    note.textContent = "Could not reach the Flask API or read its response. Check the endpoint and CORS settings.";
  } finally {
    analyzeButton.disabled = false;
    analyzeButton.firstChild.textContent = "Analyze audio ";
  }
});

function renderPrediction(result, media) {
  const empty = document.querySelector(".result-empty");
  empty.innerHTML = `<span class="panel-kicker">PREDICTED GENRE</span><div class="live-result-icon">♫</div><h3>${escapeHtml(result.prediction)}</h3><p>Top match returned by the configured Random Forest API.</p><div class="result-audio-meta">${escapeHtml(fileInput.files[0].name)} <span>${Number.isFinite(media.duration) ? `${Math.floor(media.duration)} sec` : "WAV audio"}</span></div>`;
  const list = document.querySelector(".confidence-list");
  list.replaceChildren();
  result.top_genres.slice(0, 3).forEach((item, index) => {
    const score = Math.max(0, Math.min(100, Number(item.score) || 0));
    const row = document.createElement("div");
    row.innerHTML = `<span>0${index + 1}</span><b>${escapeHtml(item.genre)}</b><i style="--score:${score}%"></i><small>${score.toFixed(1)}%</small>`;
    list.append(row);
  });
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
}
