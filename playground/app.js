(() => {
  const GITHUB_USER = 'unnati9319-art';
  const RAW_STATE_URL = `https://raw.githubusercontent.com/${GITHUB_USER}/${GITHUB_USER}/main/data/arcade_state.json`;

  // ---------- Retro Web Audio Synth ----------
  let sfxEnabled = true;
  let audioCtx = null;

  function playTone(freq, duration = 0.08, type = 'triangle', gainVal = 0.08) {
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
      // AudioContext unavailable in headless/restricted environments
    }
  }

  const sfxToggle = document.getElementById('sfxToggle');
  if (sfxToggle) {
    sfxToggle.addEventListener('click', () => {
      sfxEnabled = !sfxEnabled;
      sfxToggle.textContent = sfxEnabled ? '🔊 SFX: ON' : '🔇 SFX: OFF';
      sfxToggle.setAttribute('aria-pressed', String(sfxEnabled));
      if (sfxEnabled) playTone(587, 0.07);
    });
  }

  // ---------- Lens Switcher ----------
  const LENS_COPY = {
    vibe: "Give me an annoying everyday friction, a coffee, and a browser tab—I'll prototype something playable before sunset using React, Web Audio, Three.js, and AI.",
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

  // ---------- Idea Machine ----------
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
    'Playful retro-arcade XP streaks'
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
        playTone(360 + ticks * 40, 0.03);
        if (ticks >= 7) {
          clearInterval(timer);
          customInput.value = `${frictionEl.textContent} -> ${powerEl.textContent} (${formatEl.textContent})`;
          syncPitchUrl();
          playTone(784, 0.12, 'sine');
        }
      }, 65);
    });
  }

  if (customInput) {
    customInput.addEventListener('input', syncPitchUrl);
    syncPitchUrl();
  }

  // ---------- Live Arcade State Hydration ----------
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
        // try fallback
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

  // ---------- Shipped Arcade Cabinets ----------
  const PROJECTS = [
    {
      name: 'Sayable (SpeakCoach)',
      badge: 'LIVE AI WEB APP',
      cats: ['live', 'product'],
      desc: 'Live spoken-English coach pairing Gemini transcription with deterministic WPM, filler-word, and silence-pause detection.',
      live: `https://${GITHUB_USER}.github.io/SpeakCoach/`,
      repo: `https://github.com/${GITHUB_USER}/SpeakCoach`
    },
    {
      name: 'InteractUp Nexus',
      badge: '3D + WEB AUDIO',
      cats: ['live', 'product'],
      desc: 'National Hackathon UX reimagination featuring a 30s Live Speak Studio, Web Audio spectrum, and Three.js 3D Streak Arena.',
      live: `https://${GITHUB_USER}.github.io/interactup-nexus/`,
      repo: `https://github.com/${GITHUB_USER}/interactup-nexus`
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
      name: 'Wakefit Ergonomics 3D',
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
      liveLabel: 'Watch Demo',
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

      const top = document.createElement('div');
      const badge = document.createElement('span');
      badge.className = 'cabinet-badge';
      badge.textContent = p.badge;
      const title = document.createElement('h3');
      title.textContent = p.name;
      const desc = document.createElement('p');
      desc.textContent = p.desc;
      top.append(badge, title, desc);

      const links = document.createElement('div');
      links.className = 'cabinet-links';
      if (p.live) {
        const aLive = document.createElement('a');
        aLive.className = 'cab-link live';
        aLive.href = p.live;
        aLive.target = '_blank';
        aLive.rel = 'noreferrer';
        aLive.textContent = p.liveLabel || 'Play Live';
        links.appendChild(aLive);
      }
      const aRepo = document.createElement('a');
      aRepo.className = 'cab-link';
      aRepo.href = p.repo;
      aRepo.target = '_blank';
      aRepo.rel = 'noreferrer';
      aRepo.textContent = 'Source Repo';
      links.appendChild(aRepo);

      card.append(top, links);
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

  // ---------- Spark Catcher HTML5 Canvas Mini-Game ----------
  const canvas = document.getElementById('arcadeCanvas');
  const ctx = canvas ? canvas.getContext('2d') : null;
  const overlay = document.getElementById('gameOverlay');
  const startBtn = document.getElementById('startGameBtn');
  const scoreEl = document.getElementById('gameScore');
  const timeEl = document.getElementById('gameTime');
  const highScoreEl = document.getElementById('metricHighScore');

  const STORAGE_KEY = 'unnati_arcade_high_score';
  let highScore = Number(localStorage.getItem(STORAGE_KEY) || 0);
  if (highScoreEl) highScoreEl.textContent = String(highScore);

  const player = { x: 230, y: 270, w: 60, h: 18, speed: 6.5 };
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
    ctx.fillStyle = '#060911';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = 'rgba(0, 245, 212, 0.08)';
    for (let x = 20; x < canvas.width; x += 32) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, canvas.height);
      ctx.stroke();
    }
    ctx.fillStyle = '#00f5d4';
    ctx.fillRect(player.x, player.y, player.w, player.h);
  }
  drawStaticScene();

  function spawnItem() {
    const roll = Math.random();
    let kind = 'idea';
    if (roll < 0.22) kind = 'bug';
    else if (roll < 0.42) kind = 'bolt';

    items.push({
      kind,
      x: 24 + Math.random() * (canvas.width - 48),
      y: -16,
      vy: 2.3 + Math.random() * 2.1,
      r: 13
    });
  }

  function addBurst(x, y, color) {
    for (let i = 0; i < 8; i += 1) {
      sparksParticles.push({
        x,
        y,
        vx: (Math.random() - 0.5) * 4.5,
        vy: (Math.random() - 0.5) * 4.5,
        life: 18,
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
      overlay.querySelector('.overlay-title').textContent = `TIME UP! FINAL SCORE: ${score}`;
      overlay.querySelector('.overlay-sub').textContent = `High Score: ${highScore} · Ready for another vibe sprint?`;
      startBtn.textContent = '▶ PLAY AGAIN';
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

    ctx.fillStyle = '#060911';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Subtle arcade grid
    ctx.strokeStyle = 'rgba(155, 93, 229, 0.1)';
    for (let x = 24; x < canvas.width; x += 36) {
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, canvas.height);
      ctx.stroke();
    }

    // Player Neon Tray
    ctx.fillStyle = '#00f5d4';
    ctx.fillRect(player.x, player.y, player.w, player.h);
    ctx.fillStyle = '#ff4d8d';
    ctx.fillRect(player.x + 8, player.y + 4, player.w - 16, 4);

    // Falling Sparks & Bugs
    for (let i = items.length - 1; i >= 0; i -= 1) {
      const it = items[i];
      it.y += it.vy;

      const color = it.kind === 'bug' ? '#ff4d8d' : it.kind === 'bolt' ? '#ffb703' : '#00f5d4';
      if (it.kind === 'bug') {
        // Retro pixel invader silhouette
        ctx.fillStyle = '#ff4d8d';
        ctx.fillRect(it.x - 10, it.y - 7, 20, 11);
        ctx.fillRect(it.x - 13, it.y - 3, 26, 6);
        ctx.fillRect(it.x - 9, it.y + 4, 4, 4);
        ctx.fillRect(it.x + 5, it.y + 4, 4, 4);
        ctx.fillStyle = '#060911';
        ctx.fillRect(it.x - 6, it.y - 4, 4, 4);
        ctx.fillRect(it.x + 2, it.y - 4, 4, 4);
      } else if (it.kind === 'bolt') {
        // Glowing golden lightning shard
        ctx.fillStyle = '#ffb703';
        ctx.beginPath();
        ctx.moveTo(it.x + 2, it.y - 13);
        ctx.lineTo(it.x - 8, it.y + 1);
        ctx.lineTo(it.x - 1, it.y + 1);
        ctx.lineTo(it.x - 4, it.y + 13);
        ctx.lineTo(it.x + 8, it.y - 2);
        ctx.lineTo(it.x + 1, it.y - 2);
        ctx.closePath();
        ctx.fill();
      } else {
        // Cyan Idea Spark orb
        ctx.beginPath();
        ctx.arc(it.x, it.y, it.r, 0, Math.PI * 2);
        ctx.fillStyle = '#00f5d4';
        ctx.fill();
        ctx.fillStyle = '#060911';
        ctx.fillRect(it.x - 6, it.y - 1.5, 12, 3);
        ctx.fillRect(it.x - 1.5, it.y - 6, 3, 12);
      }

      const hitX = it.x + it.r >= player.x && it.x - it.r <= player.x + player.w;
      const hitY = it.y + it.r >= player.y && it.y - it.r <= player.y + player.h;

      if (hitX && hitY) {
        if (it.kind === 'bug') {
          score = Math.max(0, score - 15);
          playTone(180, 0.12, 'sawtooth');
        } else if (it.kind === 'bolt') {
          score += 25;
          playTone(880, 0.08, 'sine');
        } else {
          score += 10;
          playTone(660, 0.06, 'triangle');
        }
        addBurst(it.x, it.y, color);
        if (scoreEl) scoreEl.textContent = String(score);
        items.splice(i, 1);
      } else if (it.y - it.r > canvas.height) {
        items.splice(i, 1);
      }
    }

    // Particles
    for (let i = sparksParticles.length - 1; i >= 0; i -= 1) {
      const pt = sparksParticles[i];
      pt.x += pt.vx;
      pt.y += pt.vy;
      pt.life -= 1;
      ctx.fillStyle = pt.color;
      ctx.fillRect(pt.x, pt.y, 4, 4);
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
