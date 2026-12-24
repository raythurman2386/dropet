// dropet web host: the pet itself (simulation + 120x80 pixel renderer) is the Blood-compiled
// WebAssembly module `dropet_web.wasm`. This file only bridges the browser: canvas pixels,
// pointer/keyboard/buttons, localStorage save text, and the demo/live toggle.
(() => {
  'use strict';

  const W = 120, H = 80, PIX = W * H * 4;
  const SAVE_KEY = 'dropet.save.v1';
  const SAVE_CAP = 8192;
  const NATIVE_FPS = 20;

  const $ = (id) => document.getElementById(id);
  const canvas = $('screen');
  const ctx = canvas.getContext('2d', { alpha: false });
  const image = ctx.createImageData(W, H);
  const errBox = $('error');
  const badge = $('badge');
  const modeLabel = $('mode-label');
  const saveLabel = $('save-label');
  const hint = $('hint');
  const dot = $('dot');
  const buttons = {
    feed: $('btn-feed'),
    play: $('btn-play'),
    poke: $('btn-poke'),
    wash: $('btn-wash'),
    demo: $('btn-demo'),
    fresh: $('btn-new'),
  };
  // logical canvas coordinates of the in-art bottom bar buttons (x: 4/32/60/88, y: 70..77)
  const BAR = {
    feed: [17, 74],
    play: [45, 74],
    poke: [73, 74],
    wash: [101, 74],
  };

  let e = null;
  let handle = 0n;
  let outPtr = 0, saveInPtr = 0, saveOutPtr = 0;
  let mode = 'live'; // 'live' | 'demo'
  let liveAnim = 0, demoAnim = 0;
  let lastFrameMs = 0, lastLiveDraw = 0, lastDemoDraw = 0;
  let saveTimer = 0, lastSaveAt = 0;
  let storageOK = true;

  function fail(message) {
    errBox.hidden = false;
    errBox.textContent = message;
  }

  function nowSec() { return BigInt(Math.floor(Date.now() / 1000)); }
  function localHour() { return BigInt(new Date().getHours()); }

  function setSaveLabel(text) { saveLabel.textContent = text; }

  function saveNow() {
    if (!e || handle === 0n || mode !== 'live') return;
    try {
      const n = e.pet_save_text(handle, saveOutPtr, SAVE_CAP);
      if (!n) return;
      const bytes = new Uint8Array(e.memory.buffer, saveOutPtr, n);
      const text = new TextDecoder().decode(bytes);
      if (storageOK) {
        try {
          localStorage.setItem(SAVE_KEY, text);
          setSaveLabel('saved in this browser');
        } catch (_) {
          storageOK = false;
          setSaveLabel('session only (storage blocked)');
        }
      }
      lastSaveAt = Date.now();
    } catch (err) {
      console.error('dropet save failed', err);
    }
  }

  function saveSoon() {
    if (saveTimer) clearTimeout(saveTimer);
    saveTimer = setTimeout(() => { saveTimer = 0; saveNow(); }, 350);
  }

  function readStoredSave() {
    try {
      const s = localStorage.getItem(SAVE_KEY) || '';
      return s;
    } catch (_) {
      storageOK = false;
      setSaveLabel('session only (storage blocked)');
      return '';
    }
  }

  function draw() {
    const rgba = new Uint8ClampedArray(e.memory.buffer, outPtr, PIX);
    image.data.set(rgba);
    ctx.putImageData(image, 0, 0);
  }

  function clickAt(cx, cy) {
    if (!e || handle === 0n || mode !== 'live') return 0;
    const changed = e.pet_click(handle, cx, cy, nowSec());
    if (changed) saveSoon();
    return changed;
  }

  function flash(name) {
    const b = buttons[name];
    if (!b) return;
    b.classList.add('hit');
    setTimeout(() => b.classList.remove('hit'), 190);
  }

  function pressBar(name) {
    flash(name);
    const p = BAR[name];
    clickAt(p[0], p[1]);
  }

  function refreshModeUi() {
    const live = mode === 'live';
    for (const k of ['feed', 'play', 'poke', 'wash', 'fresh']) buttons[k].disabled = !live;
    buttons.demo.textContent = live ? 'Watch demo' : 'Back to my pet';
    badge.hidden = live;
    badge.textContent = 'demo';
    badge.classList.toggle('demo', !live);
    modeLabel.textContent = live ? 'Live pet' : 'Demo reel';
    dot.style.background = live ? 'var(--teal)' : 'var(--gold)';
    dot.style.boxShadow = live ? '0 0 8px var(--teal)' : '0 0 8px var(--gold)';
    hint.textContent = live
      ? 'Hover to make its eyes follow you.'
      : '48 s scripted loop: egg → hatch → child → Sanguine → Clot → Curdle → sleep.';
  }

  function toggleDemo() {
    if (!e) return;
    if (mode === 'live') {
      saveNow();
      mode = 'demo';
      demoAnim = 0;
      lastDemoDraw = 0;
      e.pet_set_demo(handle, 1);
    } else {
      mode = 'live';
      lastLiveDraw = 0;
      e.pet_set_demo(handle, 0);
    }
    refreshModeUi();
  }

  function newEgg() {
    if (!e) return;
    if (mode !== 'live') {
      mode = 'live';
      e.pet_set_demo(handle, 0);
      refreshModeUi();
    }
    let ok = true;
    try { ok = window.confirm('Start a fresh egg? Your current drop will be replaced (next generation).'); } catch (_) { ok = true; }
    if (!ok) return;
    const changed = e.pet_reset(handle, nowSec());
    if (changed) saveSoon();
    lastLiveDraw = 0;
  }

  function canvasPoint(ev) {
    const r = canvas.getBoundingClientRect();
    return [
      ((ev.clientX - r.left) / r.width) * W,
      ((ev.clientY - r.top) / r.height) * H,
      ev.clientX >= r.left && ev.clientX < r.right && ev.clientY >= r.top && ev.clientY < r.bottom,
    ];
  }

  function wireInput() {
    canvas.addEventListener('pointerdown', (ev) => {
      if (ev.button !== undefined && ev.button !== 0 && ev.pointerType === 'mouse') return;
      ev.preventDefault();
      const [cx, cy] = canvasPoint(ev);
      clickAt(cx, cy);
    });
    canvas.addEventListener('pointermove', (ev) => {
      if (!e || mode !== 'live') return;
      const [cx, cy] = canvasPoint(ev);
      e.pet_gaze(handle, cx, cy, 1);
    });
    canvas.addEventListener('pointerleave', () => {
      if (e && mode === 'live') e.pet_gaze(handle, 0, 0, 0);
    });
    buttons.feed.addEventListener('click', () => pressBar('feed'));
    buttons.play.addEventListener('click', () => pressBar('play'));
    buttons.poke.addEventListener('click', () => pressBar('poke'));
    buttons.wash.addEventListener('click', () => pressBar('wash'));
    buttons.demo.addEventListener('click', toggleDemo);
    buttons.fresh.addEventListener('click', newEgg);

    window.addEventListener('keydown', (ev) => {
      if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
      const tag = ev.target && ev.target.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      // Let focused HTML buttons handle Space/Enter themselves.
      if ((ev.key === ' ' || ev.key === 'Enter') && tag === 'BUTTON') return;
      if (mode !== 'live') {
        if (ev.key === 'Escape') { ev.preventDefault(); toggleDemo(); }
        return;
      }
      const k = ev.key;
      if (k === 'f' || k === 'F' || k === '1') { ev.preventDefault(); pressBar('feed'); }
      else if (k === 'p' || k === 'P' || k === '2') { ev.preventDefault(); pressBar('play'); }
      else if (k === ' ' || k === 'x' || k === 'X' || k === '3') { ev.preventDefault(); pressBar('poke'); }
      else if (k === 'c' || k === 'C' || k === 'w' || k === 'W' || k === '4') { ev.preventDefault(); pressBar('wash'); }
    });

    // Save whenever the page is being hidden/closed.
    document.addEventListener('visibilitychange', () => { if (document.hidden) saveNow(); });
    window.addEventListener('pagehide', saveNow);
    window.addEventListener('beforeunload', saveNow);
  }

  function loop(ms) {
    requestAnimationFrame(loop);
    if (!e || handle === 0n) return;
    const dt = lastFrameMs ? Math.min(0.12, Math.max(0, (ms - lastFrameMs) / 1000)) : 0.05;
    lastFrameMs = ms;
    if (mode === 'live') {
      liveAnim += dt;
      if (!lastLiveDraw || ms - lastLiveDraw >= 1000 / NATIVE_FPS - 2) {
        lastLiveDraw = ms;
        const dirty = e.pet_step(handle, nowSec(), liveAnim, localHour());
        if (dirty) saveSoon();
        e.pet_render(handle, nowSec(), liveAnim, outPtr, PIX);
        draw();
        if (Date.now() - lastSaveAt > 5000) saveNow();
      }
    } else {
      demoAnim += dt;
      if (!lastDemoDraw || ms - lastDemoDraw >= 30) {
        lastDemoDraw = ms;
        e.pet_render(handle, nowSec(), demoAnim, outPtr, PIX);
        draw();
      }
    }
  }

  async function boot() {
    if (!window.WebAssembly) throw new Error('This browser does not support WebAssembly.');
    const res = await fetch('dropet_web.wasm', { cache: 'no-cache' });
    if (!res.ok) throw new Error(`dropet_web.wasm: HTTP ${res.status}`);
    const bytes = await res.arrayBuffer();
    const { instance } = await WebAssembly.instantiate(bytes, {});
    e = instance.exports;
    outPtr = e.blood_alloc(PIX, 1);
    saveInPtr = e.blood_alloc(SAVE_CAP, 1);
    saveOutPtr = e.blood_alloc(SAVE_CAP, 1);
    if (!outPtr || !saveInPtr || !saveOutPtr) throw new Error('WebAssembly allocator returned null');

    const stored = readStoredSave();
    let saveLen = 0;
    if (stored.length) {
      const enc = new TextEncoder().encode(stored);
      if (enc.length <= SAVE_CAP) {
        new Uint8Array(e.memory.buffer, saveInPtr, enc.length).set(enc);
        saveLen = enc.length;
      }
    }
    handle = e.pet_open(saveInPtr, saveLen, nowSec(), localHour(), 0);
    if (handle === 0n) throw new Error('pet_open failed');

    if (!storageOK) setSaveLabel('session only (storage blocked)');
    else if (!stored.length) saveNow();
    else saveSoon(); // persist offline catch-up

    wireInput();
    refreshModeUi();
    requestAnimationFrame(loop);
  }

  boot().catch((err) => {
    console.error(err);
    const local = location.protocol === 'file:';
    fail(
      'dropet could not start.\n' + (err && err.message ? err.message : String(err)) +
      (local ? '\n\nYou opened this page from file:// — browsers cannot fetch dropet_web.wasm there. Serve the folder over http(s) instead, e.g. `python3 -m http.server`.' : '')
    );
  });
})();
