/* Guided workout session: server-owned set data, persisted RPE and wall-clock timers. */
(() => {
  'use strict';
  const root = document.getElementById('guided-session');
  if (!root) return;
  document.body.classList.add('gw-active-session');

  const el = id => document.getElementById(id);
  const exercises = JSON.parse(el('gd-exercises-data').textContent);
  const recorded = JSON.parse(el('gd-recorded-data').textContent);
  const csrf = root.querySelector('#gd-csrf input[name="csrfmiddlewaretoken"]').value;
  const steps = exercises.flatMap(exercise =>
    Array.from({length: exercise.sets}, (_, i) => ({exercise, set: i + 1})));
  const completed = new Set(recorded.map(v => v.exercise_id + ':' + v.set_number));
  const key = step => step.exercise.id + ':' + step.set;
  const total = steps.length;
  const toFa = value => String(value).replace(/\d/g, n => '۰۱۲۳۴۵۶۷۸۹'[n]);
  const tips = [
    'نفست را حبس نکن. موقع بخش دشوار حرکت بازدم، و هنگام بازگشت دم طبیعی داشته باش.',
    'در استراحت، شانه‌ها را رها کن و با نفس‌های آرام به الگوی طبیعی تنفس برگرد.',
    'اگر نمی‌توانی یک جملهٔ کوتاه بگویی، فشار تمرین ممکن است بالا باشد. استراحت بیشتری بکن.',
    'به جای عجله، فرم ست بعدی را مرور کن؛ حرکت کنترل‌شده از تکرار سریع مهم‌تر است.',
    'برای ست بعد، وزنه یا شدت را فقط وقتی حفظ کن که بتوانی فرم صحیح را کنترل کنی.',
    'استراحت بخشی از برنامه است. در صورت نیاز، زمان بیشتری برای بازیابی ضربان تنفس بگذار.',
    'در حرکت مقاومتی هنگام زور زدن بازدم کن؛ نگه‌داشتن نفس می‌تواند فشار خون را بالا ببرد.',
    'اگر درد غیرمعمول، سرگیجه یا تنگی نفس داری، تمرین را متوقف کن و از متخصص کمک بگیر.',
  ];
  // Evidence for these general coaching tips:
  // https://www.cdc.gov/physicalactivity/basics/measuring/index.html
  // https://my.clevelandclinic.org/health/articles/17450-rated-perceived-exertion-rpe-scale
  // https://pmc.ncbi.nlm.nih.gov/articles/PMC11209834/
  // https://www.heart.org/en/healthy-living/exercise-and-physical-activity/fitness-basics/strength-and-resistance-training-exercise
  const storageKey = 'myfit-session-timer:' + root.dataset.recordUrl;
  const btn = {start: el('gd-start'), done: el('gd-done-set'), save: el('gd-save'), skip: el('gd-skip-rest')};
  const progress = el('gd-progress-fill');
  const bar = root.querySelector('.pf-coach-progressbar');
  const rating = el('gd-rpe');
  let current = steps.findIndex(step => !completed.has(key(step)));
  let phase = 'ready';
  let endsAt = 0;
  let totalSeconds = 0;
  let elapsedSeconds = 0;
  let pendingNext = -1;
  let timer = null;
  let saving = false;
  let lastMediaId = null;

  function visible(node, show) { node.hidden = !show; }
  function clock(seconds) {
    const n = Math.max(0, Math.ceil(seconds));
    return toFa(String(Math.floor(n / 60)).padStart(2, '0') + ':' + String(n % 60).padStart(2, '0'));
  }
  function flashError(message) { el('gd-error').textContent = message; visible(el('gd-error'), true); }
  function clearError() { visible(el('gd-error'), false); }
  function clearTick() { if (timer !== null) { clearInterval(timer); timer = null; } }
  function storeClock() {
    try { sessionStorage.setItem(storageKey, JSON.stringify({phase, endsAt, totalSeconds, current, pendingNext})); } catch (_) { /* optional */ }
  }
  function clearClock() { try { sessionStorage.removeItem(storageKey); } catch (_) { /* optional */ } }
  function mediaFor(exercise) {
    if (lastMediaId === exercise.id) return;
    lastMediaId = exercise.id;
    const slot = el('gd-media');
    slot.replaceChildren();
    const media = exercise.media || {};
    let node;
    if (media.video) {
      node = document.createElement('video');
      node.controls = true; node.playsInline = true; node.preload = 'metadata';
      node.src = media.video;
      if (media.image) node.poster = media.image;
    } else if (media.embed) {
      node = document.createElement('iframe');
      node.src = media.embed;
      node.loading = 'lazy';
      node.title = 'آموزش ' + exercise.name;
      node.allow = 'accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
    } else if (media.gif || media.image) {
      node = document.createElement('img');
      node.src = media.gif || media.image;
      node.loading = 'lazy';
      node.alt = 'تصویر اجرای ' + exercise.name;
    } else {
      node = document.createElement('div');
      node.className = 'pf-media-empty';
      const icon = document.createElement('i');
      icon.className = 'fa-solid fa-person-running';
      node.append(icon, document.createTextNode('رسانهٔ آموزشی برای این حرکت ثبت نشده؛ نکات مربی را بخوان.'));
    }
    slot.appendChild(node);
    el('gd-instructions').textContent =
      [media.instructions, media.tips, exercise.notes].filter(Boolean).join('\n\n') ||
      'حرکت را با دامنه و سرعت کنترل‌شده انجام بده، هنگام بخش دشوار بازدم کن و در صورت درد توقف کن.';
  }
  function setProgress() {
    const percent = total ? Math.round(completed.size / total * 100) : 0;
    el('gd-progress-text').textContent = toFa(completed.size) + ' / ' + toFa(total);
    progress.style.width = percent + '%';
    bar.setAttribute('aria-valuenow', String(percent));
  }
  function render() {
    root.dataset.phase = phase;
    setProgress();
    const done = current >= steps.length || current < 0;
    visible(btn.start, !done && phase === 'ready');
    visible(btn.done, !done && phase === 'running');
    visible(btn.save, !done && phase === 'rate');
    visible(btn.skip, !done && phase === 'rest');
    visible(el('gd-rate-panel'), !done && phase === 'rate');
    visible(el('gd-rest-adjust'), !done && phase === 'rest');
    visible(el('gd-finish-form'), done);
    if (done) {
      el('gd-phase-label').textContent = 'همهٔ ست‌ها انجام شد';
      el('gd-step-label').textContent = 'پایان جلسه';
      el('gd-exercise-title').textContent = 'عالی! وقت ثبت جلسه است';
      el('gd-exercise-notes').textContent = 'سختی تمام ست‌ها ذخیره شد. حالا جلسه را به پایان ببر تا بازخورد کلی را ثبت کنی.';
      el('gd-clock').textContent = clock(0);
      el('gd-clock-label').textContent = 'جلسه کامل';
      el('gd-clock-hint').textContent = 'بازخورد پایان جلسه';
      el('gd-timer-ring').style.setProperty('--pct', '100%');
      clearTick(); clearClock(); return;
    }
    const step = steps[current];
    const exercise = step.exercise;
    el('gd-exercise-title').textContent = exercise.name;
    el('gd-step-label').textContent = toFa(current + 1) + ' از ' + toFa(total) + ' ست';
    el('gd-exercise-notes').textContent = exercise.notes || 'حرکت را با تمرکز بر کیفیت اجرا انجام بده.';
    el('gd-sets').textContent = toFa(step.set) + ' / ' + toFa(exercise.sets);
    el('gd-reps').textContent = exercise.hold_seconds ? toFa(exercise.hold_seconds) + ' ثانیه' : toFa(exercise.reps) + ' تکرار';
    el('gd-rest').textContent = toFa(exercise.rest_seconds) + ' ثانیه';
    mediaFor(exercise);
    if (phase === 'ready') {
      const target = exercise.hold_seconds || exercise.reps * 3;
      el('gd-phase-label').textContent = 'ست بعدی آماده است';
      el('gd-clock-label').textContent = exercise.hold_seconds ? 'زمان نگه‌داشتن' : 'زمان پیشنهادی اجرا';
      el('gd-clock-hint').textContent = exercise.hold_seconds ? 'زمان از برنامهٔ تو گرفته شده' : 'هر تکرار تقریباً ۳ ثانیه؛ با پایان ست دستی ادامه بده';
      el('gd-clock').textContent = clock(target);
      el('gd-timer-ring').style.setProperty('--pct', '0%');
    } else if (phase === 'rate') {
      el('gd-phase-label').textContent = 'ثبت سختی ست';
      el('gd-clock-label').textContent = 'ست تمام شد';
      el('gd-clock-hint').textContent = 'امتیازت مسیر پیشنهادهای بعدی را بهتر می‌کند';
    } else if (phase === 'rest') {
      el('gd-phase-label').textContent = 'استراحت بین ست‌ها';
      el('gd-clock-label').textContent = 'زمان بازیابی';
      el('gd-clock-hint').textContent = 'در صورت نیاز بیشتر استراحت کن';
    } else {
      el('gd-phase-label').textContent = 'در حال اجرا';
      el('gd-clock-label').textContent = exercise.hold_seconds ? 'نگه داشتن حرکت' : 'راهنمای زمان اجرای ست';
      el('gd-clock-hint').textContent = 'اگر ست تمام شد، دکمهٔ پایان را بزن';
    }
  }
  function tick() {
    const remaining = Math.max(0, (endsAt - Date.now()) / 1000);
    el('gd-clock').textContent = clock(remaining);
    const pct = totalSeconds ? (1 - remaining / totalSeconds) * 100 : 100;
    el('gd-timer-ring').style.setProperty('--pct', Math.min(100, Math.max(0, pct)) + '%');
    if (remaining > 0) return;
    clearTick(); clearClock();
    if (phase === 'running') {
      elapsedSeconds = totalSeconds;
      phase = 'rate';
      render();
    } else if (phase === 'rest') {
      current = pendingNext;
      phase = 'ready';
      render();
    }
  }
  function beginCountdown(seconds, targetPhase) {
    phase = targetPhase;
    totalSeconds = Math.max(1, seconds);
    endsAt = Date.now() + totalSeconds * 1000;
    storeClock();
    render();
    clearTick();
    tick();
    if (phase === targetPhase) timer = setInterval(tick, 200);
  }
  btn.start.addEventListener('click', () => {
    if (current < 0 || current >= steps.length) return;
    clearError();
    const exercise = steps[current].exercise;
    elapsedSeconds = 0;
    beginCountdown(exercise.hold_seconds || Math.max(12, exercise.reps * 3), 'running');
    if (window.matchMedia('(max-width: 768px)').matches) {
      const media = el('gd-coaching-media');
      if (media) window.requestAnimationFrame(() => media.scrollIntoView({
        behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
        block: 'start'
      }));
    }
  });
  btn.done.addEventListener('click', () => {
    if (phase !== 'running') return;
    elapsedSeconds = Math.max(0, totalSeconds - Math.max(0, Math.ceil((endsAt - Date.now()) / 1000)));
    phase = 'rate';
    clearTick(); clearClock();
    render();
  });
  rating.addEventListener('input', () => { el('gd-rpe-value').textContent = toFa(rating.value); });
  btn.save.addEventListener('click', async () => {
    if (saving || phase !== 'rate' || current < 0 || current >= steps.length) return;
    saving = true; btn.save.disabled = true; clearError();
    const step = steps[current];
    try {
      const response = await fetch(root.dataset.recordUrl, {
        method: 'POST',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        credentials: 'same-origin',
        body: JSON.stringify({exercise_id: step.exercise.id, set_number: step.set,
          difficulty: Number(rating.value), elapsed_seconds: Math.min(3600, Math.max(0, Math.round(elapsedSeconds)))})
      });
      const result = await response.json();
      if (!response.ok || !result.saved) throw Error(result.error || 'ارتباط با سرور برقرار نشد.');
      completed.add(key(step));
      const previousExercise = step.exercise;
      current = steps.findIndex(item => !completed.has(key(item)));
      rating.value = 5; el('gd-rpe-value').textContent = toFa(5);
      if (current === -1) {
        current = steps.length; phase = 'done'; clearClock(); render();
      } else {
        pendingNext = current;
        current = steps.findIndex(item => key(item) === key(step));
        if (previousExercise.rest_seconds > 0) {
          const tipIndex = (completed.size - 1) % tips.length;
          el('gd-tip').textContent = tips[tipIndex];
          beginCountdown(previousExercise.rest_seconds, 'rest');
        } else {
          current = pendingNext; phase = 'ready'; render();
        }
      }
    } catch (error) {
      flashError(error.message || 'ذخیره نشد، لطفاً دوباره تلاش کن.');
    } finally { saving = false; btn.save.disabled = false; }
  });
  btn.skip.addEventListener('click', () => {
    if (phase !== 'rest') return;
    clearTick(); clearClock(); current = pendingNext; phase = 'ready'; render();
  });
  el('gd-rest-minus').addEventListener('click', () => adjustRest(-15));
  el('gd-rest-plus').addEventListener('click', () => adjustRest(15));
  function adjustRest(delta) {
    if (phase !== 'rest') return;
    const remaining = Math.max(0, (endsAt - Date.now()) / 1000);
    const revised = Math.max(5, Math.ceil(remaining) + delta);
    const elapsed = Math.max(0, totalSeconds - remaining);
    totalSeconds = elapsed + revised;
    endsAt = Date.now() + revised * 1000;
    storeClock();
    tick();
  }
  window.addEventListener('pagehide', () => { if (phase === 'running' || phase === 'rest') storeClock(); });
  function restore() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(storageKey));
      if (!saved || !Number.isInteger(saved.current)) return;
      if (!['running','rest'].includes(saved.phase)) return;
      if (saved.current < 0 || saved.current >= steps.length) return;
      if (saved.phase === 'running' && completed.has(key(steps[saved.current]))) return;
      current = saved.current;
      pendingNext = Number.isInteger(saved.pendingNext) ? saved.pendingNext : current;
      if (saved.phase === 'rest') {
        if (pendingNext < 0 || pendingNext >= steps.length || completed.has(key(steps[pendingNext]))) return;
      }
      phase = saved.phase;
      endsAt = saved.endsAt;
      totalSeconds = saved.totalSeconds;
      if (!Number.isFinite(endsAt) || !Number.isFinite(totalSeconds)) return;
      render(); tick();
      if (phase === saved.phase) timer = setInterval(tick, 200);
    } catch (_) { clearClock(); }
  }
  render();
  restore();
})();
