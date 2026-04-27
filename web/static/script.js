/* ─── VibeSync frontend ───────────────────────────────────────────────────
   Handles: form submission, result rendering, feedback, debug panel, weights
─────────────────────────────────────────────────────────────────────────── */

// ── State ──────────────────────────────────────────────────────────────────
const state = {
  energyTouched: false,
  acousticTouched: false,
  currentWeights: { genre: 0.40, mood: 0.20, energy: 0.20, acousticness: 0.20 },
};

// ── DOM refs ───────────────────────────────────────────────────────────────
const form        = document.getElementById('vibeForm');
const submitBtn   = document.getElementById('submitBtn');
const emptyState  = document.getElementById('emptyState');
const loadingState = document.getElementById('loadingState');
const resultsList = document.getElementById('resultsList');
const debugToggle = document.getElementById('debugToggle');
const debugBody   = document.getElementById('debugBody');
const weightsGrid = document.getElementById('weightsGrid');
const retrievedList = document.getElementById('retrievedList');
const retrievedTag  = document.getElementById('retrievedTag');
const llmExtraction = document.getElementById('llmExtraction');
const logsList    = document.getElementById('logsList');
const energyInput = document.getElementById('energy');
const energyVal   = document.getElementById('energyVal');
const acousticChk = document.getElementById('acoustic');
const resetWeightsBtn = document.getElementById('resetWeightsBtn');
const refreshLogsBtn  = document.getElementById('refreshLogsBtn');

// ── Init ───────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  renderWeights(state.currentWeights);
  updateSliderBackground(energyInput);
  retrievedList.innerHTML = '<div class="debug-item"><span class="debug-item-title">Run a recommendation to see retrieved songs.</span></div>';

  energyInput.addEventListener('input', () => {
    state.energyTouched = true;
    energyVal.textContent = parseFloat(energyInput.value).toFixed(2);
    updateSliderBackground(energyInput);
  });

  acousticChk.addEventListener('change', () => {
    state.acousticTouched = true;
  });

  form.addEventListener('submit', onSubmit);
  debugToggle.addEventListener('click', toggleDebug);
  resetWeightsBtn.addEventListener('click', resetWeights);
  refreshLogsBtn.addEventListener('click', fetchLogs);
});

// ── Slider gradient ────────────────────────────────────────────────────────
function updateSliderBackground(slider) {
  const pct = ((slider.value - slider.min) / (slider.max - slider.min)) * 100;
  slider.style.background =
    `linear-gradient(to right, var(--primary) 0%, var(--primary) ${pct}%, var(--border) ${pct}%)`;
}

// ── Form submit ────────────────────────────────────────────────────────────
async function onSubmit(e) {
  e.preventDefault();

  const vibeText     = document.getElementById('vibeText').value.trim();
  const genre        = document.getElementById('genre').value;
  const mood         = document.getElementById('mood').value;
  const energy       = parseFloat(energyInput.value);
  const likesAcoustic = acousticChk.checked;

  if (!vibeText && genre === 'any' && mood === 'any') {
    alert('Please describe your vibe or select at least one filter.');
    return;
  }

  setLoading(true);

  try {
    const res = await fetch('/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        vibe_text: vibeText,
        genre,
        mood,
        energy,
        likes_acoustic: likesAcoustic,
        energy_touched: state.energyTouched,
        acoustic_touched: state.acousticTouched,
      }),
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.error || `Server error ${res.status}`);

    renderResults(data.results);
    renderDebug(data.debug);
    state.currentWeights = data.debug.current_weights;
    renderWeights(state.currentWeights);
  } catch (err) {
    console.error(err);
    alert('Something went wrong: ' + err.message);
  } finally {
    setLoading(false);
  }
}

// ── Loading state ──────────────────────────────────────────────────────────
function setLoading(on) {
  submitBtn.disabled = on;
  submitBtn.textContent = on ? '⏳ Thinking…' : '✨ Get Recommendations';

  emptyState.classList.add('hidden');
  loadingState.classList.toggle('hidden', !on);
  // Only hide results when loading starts; renderResults() is responsible for showing them
  if (on) resultsList.classList.add('hidden');
}

// ── Render results ─────────────────────────────────────────────────────────
function renderResults(results) {
  resultsList.innerHTML = '';

  results.forEach((r, i) => {
    const li = document.createElement('li');
    li.className = 'result-card';
    li.dataset.songId = r.id;

    const scorePct = Math.round(r.score * 100);
    const fs = r.feature_scores;

    li.innerHTML = `
      <div class="card-top">
        <div class="card-rank">${i + 1}</div>
        <div class="card-info">
          <div class="card-title">${esc(r.title)}</div>
          <div class="card-meta">${esc(r.artist)}</div>
        </div>
        <div class="card-score">${r.score.toFixed(3)}</div>
      </div>

      <div class="score-bar-wrap">
        <div class="score-bar-fill" style="width:0%"
             data-target="${scorePct}%"></div>
      </div>

      <div class="card-tags">
        <span class="tag tag-genre">${esc(r.genre)}</span>
        <span class="tag tag-mood">${esc(r.mood)}</span>
        <span class="tag">⚡ ${r.energy.toFixed(2)}</span>
        <span class="tag">🎸 ${r.acousticness.toFixed(2)}</span>
      </div>

      ${r.explanation ? `<p class="card-explanation">${esc(r.explanation)}</p>` : ''}

      <div class="feature-scores">
        ${featureBar('Genre', fs.genre)}
        ${featureBar('Mood', fs.mood)}
        ${featureBar('Energy', fs.energy)}
        ${featureBar('Acoustic', fs.acousticness)}
      </div>

      <div class="feedback-row">
        <button class="btn-feedback btn-like" onclick="sendFeedback(${r.id}, 'like', this)">
          👍 Like
        </button>
        <button class="btn-feedback btn-dislike" onclick="sendFeedback(${r.id}, 'dislike', this)">
          👎 Dislike
        </button>
        <span class="feedback-msg" id="fb-${r.id}"></span>
        <button class="reasons-toggle" onclick="toggleReasons(this)">▸ Score detail</button>
      </div>
      <div class="reasons-body">
        <ul class="reasons-list">
          ${r.reasons.map(line => `<li>${esc(line)}</li>`).join('')}
        </ul>
      </div>
    `;
    resultsList.appendChild(li);
  });

  resultsList.classList.remove('hidden');
  loadingState.classList.add('hidden');

  // Animate score bars after a short delay
  requestAnimationFrame(() => {
    document.querySelectorAll('.score-bar-fill').forEach(bar => {
      bar.style.width = bar.dataset.target;
    });
  });
}

function featureBar(name, score) {
  const pct = Math.round(score * 100);
  const color = pct >= 60 ? 'var(--green)' : pct >= 30 ? 'var(--amber)' : 'var(--red)';
  return `
    <div class="feat">
      <div class="feat-name">${name}</div>
      <div class="feat-val" style="color:${color}">${score.toFixed(2)}</div>
    </div>`;
}

function toggleReasons(btn) {
  const body = btn.closest('.feedback-row').nextElementSibling;
  const open = body.classList.toggle('open');
  btn.textContent = open ? '▾ Score detail' : '▸ Score detail';
}

// ── Feedback ───────────────────────────────────────────────────────────────
async function sendFeedback(songId, action, btn) {
  // Toggle active state on buttons
  const card = btn.closest('.result-card');
  card.querySelectorAll('.btn-feedback').forEach(b => b.classList.remove('active-like', 'active-dislike'));
  btn.classList.add(action === 'like' ? 'active-like' : 'active-dislike');

  try {
    const res = await fetch('/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ song_id: songId, action }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();

    // Update weight display
    state.currentWeights = data.weights;
    renderWeights(data.weights);

    // Show brief confirmation
    const msg = document.getElementById(`fb-${songId}`);
    if (msg) {
      msg.textContent = action === 'like' ? 'Weights updated ↑' : 'Weights updated ↓';
      setTimeout(() => { msg.textContent = ''; }, 2500);
    }
  } catch (err) {
    console.error('Feedback error:', err);
  }
}

// ── Weights display ────────────────────────────────────────────────────────
const WEIGHT_LABELS = {
  genre: 'Genre',
  mood: 'Mood',
  energy: 'Energy',
  acousticness: 'Acoustic',
};

function renderWeights(weights) {
  weightsGrid.innerHTML = '';
  Object.entries(weights).forEach(([key, val]) => {
    const pct = (val * 100).toFixed(1);
    const div = document.createElement('div');
    div.className = 'weight-row';
    div.innerHTML = `
      <span class="weight-name">${WEIGHT_LABELS[key] || key}</span>
      <div class="weight-bar-wrap">
        <div class="weight-bar-fill" style="width:0%" data-target="${pct}%"
             id="wbar-${key}"></div>
      </div>
      <span class="weight-pct" id="wpct-${key}">${pct}%</span>`;
    weightsGrid.appendChild(div);
  });
  // Animate
  requestAnimationFrame(() => {
    document.querySelectorAll('.weight-bar-fill').forEach(bar => {
      bar.style.width = bar.dataset.target;
    });
  });
}

// ── Debug panel ────────────────────────────────────────────────────────────
function toggleDebug() {
  const expanded = debugToggle.getAttribute('aria-expanded') === 'true';
  debugToggle.setAttribute('aria-expanded', String(!expanded));
  debugBody.classList.toggle('hidden', expanded);
  if (!expanded) fetchLogs();
}

function renderDebug(debug) {
  // Retrieved songs
  retrievedList.innerHTML = '';
  retrievedTag.textContent = `${debug.retrieved_songs.length} songs`;
  if (!debug.retrieved_songs.length) {
    retrievedList.innerHTML = '<div class="debug-item"><span class="debug-item-title">No songs retrieved yet.</span></div>';
  } else {
    debug.retrieved_songs.forEach(s => {
      const div = document.createElement('div');
      div.className = 'debug-item';
      div.innerHTML = `
        <span class="debug-item-title">${esc(s.title)} — ${esc(s.artist)}</span>
        <span class="debug-item-score">${s.retrieval_score.toFixed(3)}</span>`;
      retrievedList.appendChild(div);
    });
  }

  // LLM extraction
  const extraction = debug.llm_extraction;
  llmExtraction.textContent = (extraction && Object.keys(extraction).length)
    ? JSON.stringify(extraction, null, 2)
    : 'No vibe text provided — LLM skipped.';
}

async function resetWeights() {
  try {
    const res = await fetch('/weights/reset', { method: 'POST' });
    const data = await res.json();
    state.currentWeights = data.weights;
    renderWeights(data.weights);
  } catch (err) {
    console.error('Reset error:', err);
  }
}

async function fetchLogs() {
  try {
    const res = await fetch('/logs');
    const data = await res.json();
    renderLogs(data.logs.reverse()); // most recent first
  } catch (err) {
    console.error('Logs error:', err);
  }
}

function renderLogs(logs) {
  logsList.innerHTML = '';
  if (!logs.length) {
    logsList.innerHTML = '<div class="debug-item"><span class="debug-item-title">No logs yet.</span></div>';
    return;
  }
  logs.slice(0, 10).forEach(entry => {
    const div = document.createElement('div');
    div.className = `log-item type-${entry.type}`;
    const ts = new Date(entry.timestamp).toLocaleTimeString();
    if (entry.type === 'recommendation') {
      div.innerHTML = `
        <div class="log-item-header">
          <span>🎵 Recommendation</span><span>${ts}</span>
        </div>
        <div class="log-item-body">
          Query: "${esc(entry.query || '—')}" · Retrieved: ${entry.retrieved_count}
        </div>`;
    } else if (entry.type === 'feedback') {
      const icon = entry.action === 'like' ? '👍' : '👎';
      div.innerHTML = `
        <div class="log-item-header">
          <span>${icon} Feedback — ${entry.action}</span><span>${ts}</span>
        </div>
        <div class="log-item-body">${esc(entry.song)}</div>`;
    }
    logsList.appendChild(div);
  });
}

// ── Util ───────────────────────────────────────────────────────────────────
function esc(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
