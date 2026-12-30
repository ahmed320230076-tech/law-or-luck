/* Drawing and controls. All calculations are in laws.js, the words are in words.js, the numbers in museum.js. */
(function () {
  "use strict";

  const L = globalThis.Laws;
  const W = globalThis.Words;
  const MUSEUM = globalThis.Museum;
  const OWN = "own";
  const START = "titius"; // the famous formula that failed
  const EXAMPLE = "1.1 2.4\n2 8.1\n3.2 20.3\n4.1 33.9\n5 49.8\n6.3 79.5"; // about 2 x^2
  const PLACES = 48; // places of the range in the chart
  const SLICE = 25; // milliseconds of work between two looks at the page
  const DRAG = 120; // milliseconds the slider must rest
  const EDGE = { left: 58, right: 14, top: 12, bottom: 40 }; // pixels around the chart
  const SVG = "http://www.w3.org/2000/svg";

  const $ = (id) => document.getElementById(id);
  const chart = $("chart");
  const formulas = new L.Formulas();

  let ready = false; // the list of formulas is made
  let chosen = START;
  let known = 0; // how many numbers were known
  let shown = false; // the later numbers are in the chart
  let own = null; // { x, y } of the text field
  let result = null; // what was found for the numbers now
  let verdict = null; // the same with everything, for other x
  let cursor = null; // the place in the chart that is read out
  let waiting = 0;

  /* ---------- the numbers now ---------- */

  const exhibit = () => MUSEUM.find((one) => one.key === chosen);

  function numbers() {
    const one = exhibit();
    if (!one) return own && { ...own, later: [], log: spread(own.y) > 30 && spread(own.x) > 3 };
    const rest = one.x.slice(known).map((x, k) => ({ x, y: one.y[known + k] }));
    return { x: one.x.slice(0, known), y: one.y.slice(0, known), later: [...rest, ...one.later], log: one.log };
  }

  const spread = (list) => Math.max(...list) / Math.min(...list);

  /* The places of the range in the chart: from the smallest to the largest x, the later ones too. */
  function places({ x, later, log }) {
    const all = [...x, ...later.map((one) => one.x)];
    const low = Math.min(...all);
    let high = Math.max(...all);
    if (!later.length) high = log ? high * (high / low) ** 0.15 : high + 0.2 * (high - low);
    const at = (part) => (log ? low * (high / low) ** part : low + part * (high - low));
    return Array.from({ length: PLACES }, (_, k) => at(k / (PLACES - 1)));
  }

  function work() {
    clearTimeout(waiting);
    waiting = 0;
    const now = numbers();
    if (!ready || !now) return;
    verdict = L.judge(formulas, now.x, now.y);
    const fan = verdict.forecast([...places(now), ...now.later.map((one) => one.x)]);
    result = {
      ...now,
      verdict: verdict.verdict,
      rivals: verdict.rivals,
      top: verdict.top(5).filter((row, k) => k === 0 || row.share >= 0.001),
      fan: fan.slice(0, PLACES),
      judged: now.later.map((one, k) => [one, fan[PLACES + k]]),
    };
    tell();
    draw();
  }

  /* ---------- words ---------- */

  function tell() {
    $("verdict").textContent = W.VERDICTS[result.verdict];
    $("message").textContent = W.verdictLine(result, formulas.shapes.length);
    $("bars").replaceChildren(...W.candidates(result, L.NAMES).map(bar));
    tellHistory();
    describe();
  }

  function tellHistory() {
    $("history").textContent = shown && exhibit() ? `${W.laterLine(result.judged)} ${exhibit().note}` : "";
    $("legend-later").hidden = !shown || !result?.later.length;
    $("later").setAttribute("aria-disabled", String(!result || shown));
  }

  function describe() {
    const what = exhibit() ? `${exhibit().name}: ${exhibit().y_name} by ${exhibit().x_name}` : "Your own numbers";
    chart.setAttribute("aria-label", `${what}. ${result.x.length} numbers known. Arrow keys read the chart.`);
  }

  function bar([words, share, kind]) {
    const node = (name, className, text = "") => Object.assign(document.createElement(name), { className, textContent: text });
    const line = node("li", kind), track = node("span", "bar"), filled = node("span", "");
    filled.style.width = `${100 * share}%`;
    track.append(filled);
    track.setAttribute("aria-hidden", "true");
    line.append(node("span", "words", words), node("span", "share", W.percent(share)), track);
    return line;
  }

  function readOut() {
    $("cell").textContent = "";
    if (cursor === null || !result) return;
    const at = result.fan[cursor];
    const step = (k) => Math.abs(result.fan[Math.max(0, Math.min(PLACES - 1, k))].x - at.x);
    const reach = Math.max(step(cursor - 1), step(cursor + 1)) / 2;
    const near = [...result.x.map((x, k) => ({ x, y: result.y[k] })), ...(shown ? result.later : [])]
      .filter((one) => Math.abs(one.x - at.x) <= reach).map((one) => `x = ${W.plain(one.x)}, y = ${W.show(one.y)}`);
    $("cell").textContent = W.forecastLine(at) + (near.length ? ` Measured: ${near.slice(0, 2).join("; ")}.` : "");
  }

  /* ---------- the chart ---------- */

  function add(parent, name, attributes, text) {
    const node = document.createElementNS(SVG, name);
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    parent.append(node);
    return node;
  }

  /* Round numbers inside a range, about `many` of them. */
  function ticks(low, high, log, many) {
    if (log) {
      const from = Math.floor(Math.log10(low)), to = Math.ceil(Math.log10(high));
      const steps = to - from <= 2 ? [1, 2, 5] : [1];
      const all = [];
      for (let power = from; power <= to; power++) for (const step of steps) all.push(step * 10 ** power);
      const inside = all.filter((value) => value >= low && value <= high);
      const every = Math.ceil(inside.length / many);
      return inside.filter((_, k) => k % every === 0);
    }
    const raw = (high - low) / many, power = 10 ** Math.floor(Math.log10(raw));
    const step = power * [1, 2, 5, 10].find((value) => value * power >= raw);
    const out = [];
    for (let k = Math.ceil(low / step); k * step <= high; k++) out.push(k * step);
    return out;
  }

  /* From numbers to pixels, for one axis. */
  function scale(low, high, log, from, to) {
    const turn = log ? Math.log : (value) => value;
    const [a, b] = [turn(low), turn(high)];
    return (value) => from + ((turn(value) - a) / (b - a)) * (to - from);
  }

  function axes() {
    const { fan, y, later, log } = result;
    const values = [...y, ...later.map((one) => one.y), ...fan.map((at) => at.middle)];
    let low = Math.min(...values), high = Math.max(...values);
    if (log) [low, high] = [low / 1.3, high * 1.3];
    else [low, high] = [Math.max(0, low - 0.12 * (high - low)), high + 0.08 * (high - low)];
    const width = chart.clientWidth, height = chart.clientHeight;
    const pad = log ? 1.04 : 0;
    const x0 = fan[0].x, x1 = fan.at(-1).x, room = pad ? 0 : 0.02 * (x1 - x0);
    const [left, right] = pad ? [x0 / pad, x1 * pad] : [x0 - room, x1 + room];
    return {
      width, height, low, high, left, right, log,
      sx: scale(left, right, log, EDGE.left, width - EDGE.right),
      sy: scale(low, high, log, height - EDGE.bottom, EDGE.top),
    };
  }

  function grid(axis) {
    const { width, height, sx, sy, log } = axis;
    for (const value of ticks(axis.low, axis.high, log, 6)) {
      add(chart, "line", { class: "grid", x1: EDGE.left, x2: width - EDGE.right, y1: sy(value), y2: sy(value) });
      add(chart, "text", { x: EDGE.left - 6, y: sy(value) + 4, "text-anchor": "end" }, tick(value));
    }
    for (const value of ticks(axis.left, axis.right, log, width < 500 ? 4 : 8)) {
      const label = add(chart, "text", { y: height - EDGE.bottom + 18, "text-anchor": "middle" }, tick(value, exhibit()?.key));
      // A long number at the right end moves to the left, so that it stays inside the chart.
      label.setAttribute("x", Math.min(sx(value), width - 1 - label.getComputedTextLength() / 2));
    }
    const name = exhibit() ? exhibit().x_name : "x";
    add(chart, "text", { class: "name", x: width - EDGE.right, y: height - 6, "text-anchor": "end" }, name);
  }

  /* A year has no comma. */
  function tick(value, key) {
    const round = Number(value.toPrecision(12));
    return key === "population" ? String(round) : round.toLocaleString("en-US", { maximumFractionDigits: 6 });
  }

  function draw() {
    chart.replaceChildren();
    if (!result) return;
    const axis = axes(), { sx, sy } = axis;
    chart.setAttribute("viewBox", `0 0 ${axis.width} ${axis.height}`);
    grid(axis);
    const inside = (value) => Math.max(EDGE.top, Math.min(axis.height - EDGE.bottom, sy(Math.max(value, 1e-300))));
    const line = (key) => result.fan.map((at) => `${sx(at.x).toFixed(1)},${inside(at[key]).toFixed(1)}`);
    add(chart, "path", { class: "range", d: `M${line("low").join("L")}L${line("high").reverse().join("L")}Z` });
    add(chart, "path", { class: "middle", d: `M${line("middle").join("L")}` });
    if (cursor !== null) {
      const x = sx(result.fan[cursor].x);
      add(chart, "line", { class: "cursor", x1: x, x2: x, y1: EDGE.top, y2: axis.height - EDGE.bottom });
    }
    result.x.forEach((x, k) => add(chart, "circle", { class: "known", cx: sx(x), cy: sy(result.y[k]), r: 5 }));
    if (shown) for (const { x, y } of result.later) add(chart, "circle", { class: "later", cx: sx(x), cy: sy(y), r: 5 });
    result.axis = axis;
  }

  function point(k) {
    cursor = Math.max(0, Math.min(PLACES - 1, k));
    readOut();
    draw();
  }

  function pointAt(event) {
    if (!result) return;
    const x = event.clientX - chart.getBoundingClientRect().left;
    const far = result.fan.map((at) => Math.abs(result.axis.sx(at.x) - x));
    point(far.indexOf(Math.min(...far)));
  }

  function key(event) {
    const by = { ArrowLeft: -1, ArrowRight: 1, ArrowDown: -1, ArrowUp: 1 }[event.key];
    if (!by || !result) return;
    event.preventDefault();
    point(cursor === null ? 0 : cursor + by);
  }

  /* ---------- the controls ---------- */

  /* Something changed: forget the old answer, and find the new one after `wait` milliseconds without a further change. */
  function change(wait = 0) {
    result = verdict = cursor = null;
    shown = false;
    for (const id of ["verdict", "history", "cell", "answer"]) $(id).textContent = "";
    $("message").textContent = numbers() ? (ready ? "Judging the numbers." : progress()) : "Type or paste your numbers.";
    $("bars").replaceChildren();
    tellHistory();
    showControls();
    draw();
    clearTimeout(waiting);
    if (ready && numbers()) waiting = setTimeout(work, wait); // the page draws in between
  }

  function showControls() {
    const one = exhibit();
    $("exhibit").value = chosen;
    $("own").hidden = Boolean(one);
    $("known-field").hidden = $("later").hidden = !one;
    $("y-name").textContent = one ? one.y_name : "y";
    if (!one) {
      $("sources").textContent = "";
      return;
    }
    $("known").max = one.x.length;
    $("known").value = known;
    $("known-value").textContent = `${known} of ${one.x.length}`;
    $("known").setAttribute("aria-valuetext", `${known} of ${one.x.length}`);
    $("sources").replaceChildren("The numbers above come from: ", ...one.source.split(" ").flatMap((url, k) => {
      const link = Object.assign(document.createElement("a"), { href: url, textContent: new URL(url).hostname });
      return k ? [", ", link] : [link];
    }));
  }

  function choose(name, count) {
    chosen = name;
    const one = exhibit();
    if (one) known = Number.isInteger(count) && count >= 3 && count <= one.x.length ? count : one.x.length;
    saveAddress();
    change();
  }

  function saveAddress() {
    history.replaceState(null, "", exhibit() ? `#numbers=${chosen}&known=${known}` : `#numbers=${OWN}`);
  }

  function readAddress() {
    const given = new URLSearchParams(location.hash.slice(1));
    const name = given.get("numbers");
    const fits = name === OWN || MUSEUM.some((one) => one.key === name);
    choose(fits ? name : START, Number(given.get("known") || NaN));
  }

  function judgeOwn() {
    const read = W.readNumbers($("text").value);
    own = read.problem ? null : read;
    change();
    if (read.problem) $("message").textContent = read.problem;
  }

  function showLater() {
    if (waiting) work();
    if (!result || shown) return;
    shown = true;
    tellHistory();
    readOut();
    draw();
  }

  function ask() {
    if (waiting) work();
    const x = Number($("at").value.trim().replace(",", ".") || NaN);
    if (!(x > 0 && x < Infinity)) $("answer").textContent = "Please give a number greater than 0.";
    else if (!verdict) $("answer").textContent = "There are no judged numbers yet.";
    else {
      const at = verdict.forecast([x])[0];
      const fine = Number.isFinite(at.middle) && at.middle > 0;
      $("answer").textContent = fine ? W.forecastLine(at) : "No candidate has a value there.";
    }
  }

  function listen() {
    $("exhibit").addEventListener("change", () => choose($("exhibit").value));
    $("known").addEventListener("input", () => {
      known = Number($("known").value);
      saveAddress();
      change(DRAG);
    });
    $("later").addEventListener("click", showLater);
    $("judge").addEventListener("click", judgeOwn);
    $("example").addEventListener("click", () => {
      $("text").value = EXAMPLE;
      judgeOwn();
    });
    $("ask").addEventListener("click", ask);
    $("at").addEventListener("keydown", (event) => event.key === "Enter" && ask());
    chart.addEventListener("pointermove", pointAt);
    chart.addEventListener("pointerdown", pointAt);
    chart.addEventListener("keydown", key);
    addEventListener("hashchange", readAddress);
    addEventListener("resize", draw);
  }

  /* ---------- the list of formulas, made in small steps ---------- */

  const TOTAL = 1295365; // formulas that will be tried; a test compares it with the list
  const progress = () => `Making the list: ${formulas.tried.toLocaleString("en-US")} of ${TOTAL.toLocaleString("en-US")} formulas.`;

  function makeList(steps) {
    const end = performance.now() + SLICE;
    let step = steps.next();
    while (!step.done && performance.now() < end) step = steps.next();
    if (!step.done) {
      if (numbers()) $("message").textContent = progress();
      setTimeout(makeList, 0, steps);
      return;
    }
    ready = true;
    if (numbers()) change();
  }

  for (const one of MUSEUM) $("exhibit").append(new Option(`${one.year}: ${one.name}`, one.key));
  $("exhibit").append(new Option("My own numbers", OWN));
  listen();
  readAddress();
  setTimeout(makeList, 0, formulas.steps());
})();
