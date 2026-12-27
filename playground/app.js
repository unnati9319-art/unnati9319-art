(() => {
  const GITHUB_USER = 'unnati9319-art';
  const RAW_STATE_URL = `https://raw.githubusercontent.com/${GITHUB_USER}/${GITHUB_USER}/main/data/arcade_state.json`;

  // ---------- Light / Dark Theme Switch ----------
  const themeToggle = document.getElementById('themeToggle');
  function applyTheme(dark) {
    document.documentElement.classList.toggle('dark', dark);
    if (themeToggle) themeToggle.textContent = dark ? '☀ Light' : '☾ Dark';
  }
  const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
  applyTheme(prefersDark);
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      applyTheme(!document.documentElement.classList.contains('dark'));
    });
  }

  // ---------- Gentle Web Audio Chimes ----------
  let sfxEnabled = true;
  let audioCtx = null;

  function playTone(freq, duration = 0.08, type = 'sine', gainVal = 0.06) {
    if (!sfxEnabled) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.setValueAtTime(freq, audioCtx.currentTime);
      gain.gain.setValueAtTime(gainVal, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + duration);
    } catch (_) {
      // ignore audio errors in headless environments
    }
  }

  const sfxToggle = document.getElementById('sfxToggle');
  if (sfxToggle) {
    sfxToggle.addEventListener('click', () => {
      sfxEnabled = !sfxEnabled;
      sfxToggle.textContent = sfxEnabled ? '♪ Sound On' : '♪ Muted';
      sfxToggle.setAttribute('aria-pressed', String(sfxEnabled));
      if (sfxEnabled) playTone(587, 0.07);
    });
  }

  // ---------- Lens Switcher ----------
  const LENS_COPY = {
    vibe: "Give me an annoying everyday friction, a fresh cup of tea, and a browser tab—I'll prototype something playable before sunset using React, Web Audio, Three.js, and AI.",
    product: "0→1 execution meets Lean Six Sigma Yellow Belt discipline: SIH '25 Internal Winner, Startup Kumbh Top 5 finalist, and Business Club PM at NIT Agartala.",
    data: "Turn messy operational tables into sharp decisions: SQLite/MySQL CTEs & window functions, Python/Pandas cleaning pipelines, cohort retention, and margin stress tests.",
    voice: "IIT Guwahati Parliamentary Debate panelist & MUNSoc delegate—turning technical prototypes into stories judges and everyday users immediately get."
  };

  document.querySelectorAll('.lens-tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.lens-tab').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      const lens = btn.getAttribute('data-lens') || 'vibe';
      document.getElementById('lensBody').textContent = LENS_COPY[lens] || LENS_COPY.vibe;
      playTone(520, 0.05);
    });
  });

  // ---------- Everyday Idea Machine ----------
  const FRICTIONS = [
    '47 chaotic browser tabs open at 2 AM',
    'Awkward silence before a campus pitch',
    '3 random leftover items in a hostel fridge',
    'Long lecture PDFs nobody reads twice',
    'Forgetting voice ideas while walking to class',
    'Messy group trip expense splits',
    'Timed restroom valves wasting water in empty rooms'
  ];
  const POWERS = [
    'Web Audio rhythm & pause telemetry',
    '1-click Gemini voice-to-checklist magic',
    '3D WebGL interactive visualizers',
    'Deterministic SQLite margin engine',
    'Offline-first BLE sync + smart clamp',
    'Playful gentle daily momentum streaks'
  ];
  const FORMATS = [
    'Playable 60-second browser micro-tool',
    'Zero-login weekend web app',
    'Tiny interactive Chrome companion',
    'Mobile-friendly voice scratchpad',
    'Hardware + smartphone co-pilot'
  ];

  const frictionEl = document.getElementById('reelFriction');
  const powerEl = document.getElementById('reelPower');
  const formatEl = document.getElementById('reelFormat');
  const customInput = document.getElementById('customIdeaInput');
  const pitchLink = document.getElementById('pitchGithubLink');

  function syncPitchUrl() {
    if (!customInput || !pitchLink) return;
    const idea = encodeURIComponent(customInput.value.trim() || 'A tiny tool that solves an everyday annoyance');
    const title = encodeURIComponent(`💡 Idea: ${customInput.value.trim().slice(0, 80)}`);
    pitchLink.href = `https://github.com/${GITHUB_USER}/${GITHUB_USER}/issues/new?template=idea-spark.yml&labels=idea-spark&title=${title}&idea_text=${idea}`;
  }

  function pick(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
  }

  const spinBtn = document.getElementById('spinMachineBtn');
  if (spinBtn) {
    spinBtn.addEventListener('click', () => {
      playTone(440, 0.05);
      let ticks = 0;
      const timer = setInterval(() => {
        frictionEl.textContent = pick(FRICTIONS);
        powerEl.textContent = pick(POWERS);
        formatEl.textContent = pick(FORMATS);
        ticks += 1;
        playTone(360 + ticks * 36, 0.03);
        if (ticks >= 7) {
          clearInterval(timer);
          customInput.value = `${frictionEl.textContent} -> ${powerEl.textContent} (${formatEl.textContent})`;
          syncPitchUrl();
          playTone(784, 0.12);
        }
      }, 65);
    });
  }

  if (customInput) {
    customInput.addEventListener('input', syncPitchUrl);
    syncPitchUrl();
  }

  // ---------- Live Idea Wall & Counters ----------
  async function loadLiveState() {
    let state = null;
    for (const url of [RAW_STATE_URL, './data/arcade_state.json']) {
      try {
        const res = await fetch(url, { cache: 'no-store' });
        if (res.ok) {
          state = await res.json();
          break;
        }
      } catch (_) {
        // fallback
      }
    }
    if (!state) return;

    const sparksEl = document.getElementById('metricSparks');
    const votesEl = document.getElementById('metricVotes');
    const ideasEl = document.getElementById('metricIdeas');
    const wallList = document.getElementById('ideaWallList');

    if (sparksEl) sparksEl.textContent = String(state.sparks ?? 7);
    const voteSum = Object.values(state.votes || {}).reduce((acc, v) => acc + Number(v.count || 0), 0);
    if (votesEl) votesEl.textContent = String(voteSum);
    const ideas = Array.isArray(state.ideas) ? state.ideas : [];
    if (ideasEl) ideasEl.textContent = String(ideas.length);

    if (wallList) {
      wallList.replaceChildren();
      ideas.slice(0, 3).forEach((item) => {
        const li = document.createElement('li');
        const tag = document.createElement('strong');
        tag.textContent = `[${item.tag || 'IDEA'}] `;
        li.appendChild(tag);
        li.appendChild(document.createTextNode(`${item.idea || ''} — @${item.author || 'guest'}`));
        wallList.appendChild(li);
      });
    }
  }
  loadLiveState();

  // ---------- Open Project Stream ----------
  const PROJECTS = [
    {
      name: 'Sayable (SpeakCoach)',
      badge: 'LIVE AI WEB APP',
      cats: ['live', 'product'],
      desc: 'Live spoken-English coach pairing verbatim Gemini transcription with deterministic WPM, filler-word rate, and silence-pause telemetry.',
      live: `https://${GITHUB_USER}.github.io/SpeakCoach/`,
      repo: `https://github.com/${GITHUB_USER}/SpeakCoach`
    },
    {
      name: 'InteractUp Nexus',
      badge: '3D + WEB AUDIO',
      cats: ['live', 'product'],
      desc: 'National Hackathon UX reimagination featuring a 30s Live Speak Studio, Web Audio spectrum, and lazy-loaded Three.js 3D Streak Arena.',
      live: `https://${GITHUB_USER}.github.io/interactup-nexus/`,
      repo: `https://${GITHUB_USER}.github.io/interactup-nexus/`.includes('interactup')
        ? `https://github.com/${GITHUB_USER}/interactup-nexus`
        : ''
    },
    {
      name: 'Flushit Smart Retrofit',
      badge: 'HARDWARE + EDGE AI',
      cats: ['product'],
      desc: 'External clamp retrofit cutting commercial urinal water waste 56-71% using ESP32, BLE walk-by sync, and acoustic leak ML.',
      live: '',
      repo: `https://github.com/${GITHUB_USER}/flushit`
    },
    {
      name: 'Ergonomics in Everyday Life',
      badge: 'THREE.JS SPATIAL PITCH',
      cats: ['live', 'product'],
      desc: 'Interactive 3D WebGL deck with a real-time spinal disc strain slider and career sitting-risk calculator.',
      live: `https://${GITHUB_USER}.github.io/focused-borg/`,
      repo: `https://github.com/${GITHUB_USER}/focused-borg`
    },
    {
      name: 'Northstar Goods Audit',
      badge: 'SQL + PYTHON ANALYTICS',
      cats: ['data'],
      desc: '3-table relational SQLite & Python audit uncovering H2 electronics discount margin erosion across $495K net revenue.',
      live: '',
      repo: `https://github.com/${GITHUB_USER}/ecommerce-retention-margin-audit`
    },
    {
      name: 'Enigma Traffic AI',
      badge: 'AI COMMAND PORTAL',
      cats: ['data'],
      desc: 'AI-powered city traffic enforcement command center with 7-violation detection & official hackathon pitch demo.',
      live: 'https://youtu.be/w2mLQaTaKIQ',
      liveLabel: 'Watch Demo ↗',
      repo: `https://github.com/${GITHUB_USER}/enigma-traffic-ai`
    }
  ];

  const cabinetGrid = document.getElementById('cabinetGrid');
  function renderCabinets(filter = 'all') {
    if (!cabinetGrid) return;
    cabinetGrid.replaceChildren();
    const visible = PROJECTS.filter((p) => filter === 'all' || p.cats.includes(filter));
    visible.forEach((p) => {
      const card = document.createElement('article');
      card.className = 'cabinet';

      const badge = document.createElement('span');
      badge.className = 'cabinet-badge';
      badge.textContent = p.badge;
      const title = document.createElement('h3');
      title.textContent = p.name;
      const desc = document.createElement('p');
      desc.textContent = p.desc;

      const links = document.createElement('div');
      links.className = 'cabinet-links';
      if (p.live) {
        const aLive = document.createElement('a');
        aLive.className = 'cab-link live';
        aLive.href = p.live;
        aLive.target = '_blank';
        aLive.rel = 'noreferrer';
        aLive.textContent = p.liveLabel || 'Play Live ↗';
        links.appendChild(aLive);
      }
      const aRepo = document.createElement('a');
      aRepo.className = 'cab-link';
      aRepo.href = p.repo;
      aRepo.target = '_blank';
      aRepo.rel = 'noreferrer';
      aRepo.textContent = 'Source';
      links.appendChild(aRepo);

      card.append(badge, title, desc, links);
      cabinetGrid.appendChild(card);
    });
  }

  document.querySelectorAll('.filter-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.filter-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderCabinets(btn.getAttribute('data-filter') || 'all');
      playTone(490, 0.05);
    });
  });
  renderCabinets('all');

  // ---------- Watercolor Spark Catcher Canvas ----------
  const canvas = document.getElementById('arcadeCanvas');
  const ctx = canvas ? canvas.getContext('2d') : null;
  const overlay = document.getElementById('gameOverlay');
  const startBtn = document.getElementById('startGameBtn');
  const scoreEl = document.getElementById('gameScore');
  const timeEl = document.getElementById('gameTime');
  const highScoreEl = document.getElementById('metricHighScore');

  const STORAGE_KEY = 'unnati_studio_high_score';
  let highScore = Number(localStorage.getItem(STORAGE_KEY) || 0);
  if (highScoreEl) highScoreEl.textContent = String(highScore);

  const player = { x: 225, y: 266, w: 72, h: 10, speed: 6.8 };
  let keys = { left: false, right: false };
  let items = [];
  let sparksParticles = [];
  let score = 0;
  let timeLeft = 30;
  let running = false;
  let rafId = 0;
  let countdownId = 0;
  let spawnCounter = 0;

  function drawStaticScene() {
    if (!ctx || !canvas) return;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const grad = ctx.createLinearGradient(player.x, 0, player.x + player.w, 0);
    grad.addColorStop(0, '#7c3aed');
    grad.addColorStop(0.5, '#e83f6f');
    grad.addColorStop(1, '#f59e0b');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(player.x, player.y, player.w, player.h, 999);
    ctx.fill();
  }
  drawStaticScene();

  function spawnItem() {
    const roll = Math.random();
    let kind = 'idea';
    if (roll < 0.22) kind = 'bug';
    else if (roll < 0.42) kind = 'bolt';

    items.push({
      kind,
      x: 28 + Math.random() * (canvas.width - 56),
      y: -16,
      vy: 2.3 + Math.random() * 2.0,
      r: 13
    });
  }

  function addBurst(x, y, color) {
    for (let i = 0; i < 8; i += 1) {
      sparksParticles.push({
        x,
        y,
        vx: (Math.random() - 0.5) * 4.2,
        vy: (Math.random() - 0.5) * 4.2,
        life: 20,
        color
      });
    }
  }

  function endGame() {
    running = false;
    cancelAnimationFrame(rafId);
    clearInterval(countdownId);
    if (score > highScore) {
      highScore = score;
      localStorage.setItem(STORAGE_KEY, String(highScore));
      if (highScoreEl) highScoreEl.textContent = String(highScore);
    }
    if (overlay) {
      overlay.querySelector('.overlay-title').textContent = `Time's up — Score: ${score}`;
      overlay.querySelector('.overlay-sub').textContent = `Best Run: ${highScore} · Play again?`;
      startBtn.textContent = '▶ Play Again';
      overlay.classList.remove('hidden');
    }
    playTone(523, 0.14);
  }

  function tick() {
    if (!running || !ctx || !canvas) return;

    if (keys.left) player.x -= player.speed;
    if (keys.right) player.x += player.speed;
    player.x = Math.max(8, Math.min(canvas.width - player.w - 8, player.x));

    spawnCounter += 1;
    if (spawnCounter % 24 === 0) spawnItem();

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Smooth gradient catcher ribbon
    const grad = ctx.createLinearGradient(player.x, 0, player.x + player.w, 0);
    grad.addColorStop(0, '#7c3aed');
    grad.addColorStop(0.5, '#e83f6f');
    grad.addColorStop(1, '#f59e0b');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.roundRect(player.x, player.y, player.w, player.h, 999);
    ctx.fill();

    for (let i = items.length - 1; i >= 0; i -= 1) {
      const it = items[i];
      it.y += it.vy;

      const color = it.kind === 'bug' ? '#e83f6f' : it.kind === 'bolt' ? '#f59e0b' : '#7c3aed';
      if (it.kind === 'bug') {
        ctx.strokeStyle = '#e83f6f';
        ctx.lineWidth = 3;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(it.x - 7, it.y - 7);
        ctx.lineTo(it.x + 7, it.y + 7);
        ctx.moveTo(it.x + 7, it.y - 7);
        ctx.lineTo(it.x - 7, it.y + 7);
        ctx.stroke();
      } else if (it.kind === 'bolt') {
        ctx.fillStyle = '#f59e0b';
        ctx.beginPath();
        ctx.moveTo(it.x + 2, it.y - 12);
        ctx.lineTo(it.x - 7, it.y + 1);
        ctx.lineTo(it.x - 1, it.y + 1);
        ctx.lineTo(it.x - 4, it.y + 12);
        ctx.lineTo(it.x + 7, it.y - 2);
        ctx.lineTo(it.x + 1, it.y - 2);
        ctx.closePath();
        ctx.fill();
      } else {
        // Luminous 4-point spark droplet
        ctx.fillStyle = 'rgba(124, 58, 237, 0.2)';
        ctx.beginPath();
        ctx.arc(it.x, it.y, 14, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#7c3aed';
        ctx.beginPath();
        ctx.moveTo(it.x, it.y - 10);
        ctx.lineTo(it.x + 3, it.y - 3);
        ctx.lineTo(it.x + 10, it.y);
        ctx.lineTo(it.x + 3, it.y + 3);
        ctx.lineTo(it.x, it.y + 10);
        ctx.lineTo(it.x - 3, it.y + 3);
        ctx.lineTo(it.x - 10, it.y);
        ctx.lineTo(it.x - 3, it.y - 3);
        ctx.closePath();
        ctx.fill();
      }

      const hitX = it.x + it.r >= player.x && it.x - it.r <= player.x + player.w;
      const hitY = it.y + it.r >= player.y && it.y - it.r <= player.y + player.h;

      if (hitX && hitY) {
        if (it.kind === 'bug') {
          score = Math.max(0, score - 15);
          playTone(190, 0.12, 'triangle');
        } else if (it.kind === 'bolt') {
          score += 25;
          playTone(880, 0.08, 'sine');
        } else {
          score += 10;
          playTone(660, 0.06, 'sine');
        }
        addBurst(it.x, it.y, color);
        if (scoreEl) scoreEl.textContent = String(score);
        items.splice(i, 1);
      } else if (it.y - it.r > canvas.height) {
        items.splice(i, 1);
      }
    }

    for (let i = sparksParticles.length - 1; i >= 0; i -= 1) {
      const pt = sparksParticles[i];
      pt.x += pt.vx;
      pt.y += pt.vy;
      pt.life -= 1;
      ctx.fillStyle = pt.color;
      ctx.beginPath();
      ctx.arc(pt.x, pt.y, 2.5, 0, Math.PI * 2);
      ctx.fill();
      if (pt.life <= 0) sparksParticles.splice(i, 1);
    }

    rafId = requestAnimationFrame(tick);
  }

  function startGame() {
    if (!canvas) return;
    score = 0;
    timeLeft = 30;
    items = [];
    sparksParticles = [];
    spawnCounter = 0;
    running = true;
    if (scoreEl) scoreEl.textContent = '0';
    if (timeEl) timeEl.textContent = '30s';
    if (overlay) overlay.classList.add('hidden');
    playTone(587, 0.08);
    clearInterval(countdownId);
    countdownId = setInterval(() => {
      timeLeft -= 1;
      if (timeEl) timeEl.textContent = `${Math.max(0, timeLeft)}s`;
      if (timeLeft <= 0) endGame();
    }, 1000);
    rafId = requestAnimationFrame(tick);
  }

  if (startBtn) startBtn.addEventListener('click', startGame);

  window.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') keys.left = true;
    if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') keys.right = true;
  });
  window.addEventListener('keyup', (e) => {
    if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'A') keys.left = false;
    if (e.key === 'ArrowRight' || e.key === 'd' || e.key === 'D') keys.right = false;
  });

  if (canvas) {
    canvas.addEventListener('pointermove', (e) => {
      if (!running) return;
      const rect = canvas.getBoundingClientRect();
      const relX = ((e.clientX - rect.left) / rect.width) * canvas.width;
      player.x = Math.max(8, Math.min(canvas.width - player.w - 8, relX - player.w / 2));
    });
  }

  const leftBtn = document.getElementById('moveLeftBtn');
  const rightBtn = document.getElementById('moveRightBtn');
  if (leftBtn) {
    leftBtn.addEventListener('pointerdown', () => { keys.left = true; });
    leftBtn.addEventListener('pointerup', () => { keys.left = false; });
    leftBtn.addEventListener('pointerleave', () => { keys.left = false; });
  }
  if (rightBtn) {
    rightBtn.addEventListener('pointerdown', () => { keys.right = true; });
    rightBtn.addEventListener('pointerup', () => { keys.right = false; });
    rightBtn.addEventListener('pointerleave', () => { keys.right = false; });
  }
})();
