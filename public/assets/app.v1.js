/* BrasilBuzz — quiz pre-content (v1). Zero dependencies, defer-loaded.
 *
 * The quiz renders at the top of the story page, in the page flow (not an overlay), so its ad
 * slot is visible from the first second of the visit. Questions change in place, with no page navigation.
 *
 * Ads: the slot under the quiz card (#quiz-ad) gets a new <div class="pubad" data-pos="quiz">
 * when the visitor moves to the next question, but only if the current ad has been on screen
 * for at least MIN_AD_MS. The jsadtec lib (loaded by GTM) picks up new/removed .pubad divs
 * through its MutationObserver and defines/destroys the GPT slots.
 *
 * Events go to the dataLayer (quiz_start, quiz_answer, quiz_complete, quiz_continue) for GTM.
 */
(function () {
  'use strict';

  var MIN_AD_MS = 5000;

  function push(event, params) {
    var dl = (window.dataLayer = window.dataLayer || []);
    var o = { event: event };
    for (var k in params) o[k] = params[k];
    dl.push(o);
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  var root = document.getElementById('quiz');
  var dataEl = document.getElementById('quiz-data');
  if (!root || !dataEl) return;

  var quiz;
  try { quiz = JSON.parse(dataEl.textContent); } catch (e) { return; }
  if (!quiz || !quiz.questions || !quiz.questions.length) return;

  var total = quiz.questions.length;
  var current = 0;
  var score = 0;
  var adHost = document.getElementById('quiz-ad');
  var lastAdAt = 0;

  function placeAd(force) {
    if (!adHost) return;
    if (!force && (document.hidden || Date.now() - lastAdAt < MIN_AD_MS)) return;
    adHost.textContent = '';
    var slot = el('div', 'pubad');
    slot.setAttribute('data-pos', 'quiz');
    adHost.appendChild(slot);
    lastAdAt = Date.now();
  }

  function header() {
    var frag = document.createDocumentFragment();
    var kicker = el('div', 'quiz-kicker');
    kicker.appendChild(el('span', 'quiz-label', quiz.label || 'Quick quiz'));
    kicker.appendChild(el('span', 'quiz-progress', (current + 1) + ' / ' + total));
    frag.appendChild(kicker);
    var bar = el('div', 'quiz-bar');
    var fill = el('i');
    fill.style.width = (current / total) * 100 + '%';
    bar.appendChild(fill);
    frag.appendChild(bar);
    return frag;
  }

  function renderQuestion() {
    var q = quiz.questions[current];
    root.textContent = '';
    root.appendChild(header());

    var h = el('h2', 'quiz-q', q.q);
    h.id = 'quiz-q';
    root.appendChild(h);

    var opts = el('div', 'quiz-options');
    opts.setAttribute('role', 'group');
    opts.setAttribute('aria-labelledby', 'quiz-q');
    q.options.forEach(function (text, i) {
      var b = el('button', 'quiz-opt', text);
      b.type = 'button';
      b.addEventListener('click', function () { answer(i, opts); });
      opts.appendChild(b);
    });
    root.appendChild(opts);

    var live = el('div');
    live.setAttribute('aria-live', 'polite');
    live.id = 'quiz-live';
    root.appendChild(live);

    if (current === 0) root.appendChild(el('p', 'quiz-hint', quiz.hint || 'Tap an answer. The full story is right below.'));
  }

  function answer(i, opts) {
    var q = quiz.questions[current];
    var right = i === q.answer;
    if (right) score++;

    var buttons = opts.querySelectorAll('button');
    for (var j = 0; j < buttons.length; j++) {
      buttons[j].disabled = true;
      if (j === q.answer) buttons[j].classList.add('is-right');
      else if (j === i) buttons[j].classList.add('is-wrong');
      else buttons[j].classList.add('is-dim');
    }

    var reveal = el('div', 'quiz-reveal');
    reveal.appendChild(el('strong', null, right ? 'Correct!' : 'Not quite.'));
    reveal.appendChild(el('p', null, q.fact));
    document.getElementById('quiz-live').appendChild(reveal);

    var last = current === total - 1;
    var next = el('button', 'quiz-next', last ? 'See my score →' : 'Next question →');
    next.type = 'button';
    next.addEventListener('click', function () {
      current++;
      placeAd(false);
      if (last) renderResult(); else renderQuestion();
      root.scrollIntoView({ block: 'start', behavior: 'smooth' });
      var focusTarget = root.querySelector('.quiz-opt, .quiz-next');
      if (focusTarget) focusTarget.focus({ preventScroll: true });
    });
    root.appendChild(next);

    push('quiz_answer', { quiz_id: quiz.id, quiz_q: current + 1, quiz_correct: right });
  }

  function verdict() {
    var tiers = quiz.verdicts || [];
    var pct = score / total;
    for (var i = 0; i < tiers.length; i++) if (pct >= tiers[i].min) return tiers[i];
    return { title: 'Thanks for playing!', text: '' };
  }

  function renderResult() {
    root.textContent = '';
    var box = el('div', 'quiz-result');
    box.appendChild(el('span', 'quiz-label', 'Your score'));
    box.appendChild(el('div', 'quiz-score', score + '/' + total));
    var v = verdict();
    box.appendChild(el('div', 'quiz-verdict', v.title));
    if (v.text) box.appendChild(el('p', null, v.text));
    var go = el('button', 'quiz-next', quiz.continueLabel || 'Keep reading ↓');
    go.type = 'button';
    go.addEventListener('click', function () {
      push('quiz_continue', { quiz_id: quiz.id });
      var story = document.getElementById('story');
      if (story) story.scrollIntoView({ block: 'start', behavior: 'smooth' });
    });
    box.appendChild(go);
    root.appendChild(box);
    push('quiz_complete', { quiz_id: quiz.id, quiz_score: score, quiz_total: total });
  }

  placeAd(true);
  renderQuestion();
  push('quiz_start', { quiz_id: quiz.id });
})();
