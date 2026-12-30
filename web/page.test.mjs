// The real page in a headless browser (browser.mjs).
// Run with: node --test web/page.test.mjs (BROWSER_PATH picks the browser).
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { after, before, beforeEach, describe, test } from "node:test";
import { browser, click, close, errors, go, open, press, requests, run, send, until, view } from "./browser.mjs";

const require = createRequire(import.meta.url);
const L = require("./laws.js");
const W = require("./words.js");
const MUSEUM = require("./museum.js");
const missing = "no Chrome, Chromium or Edge found; set BROWSER_PATH";
if (!browser && process.env.CI) test("a browser is installed", () => assert.fail(missing));

/* ---------- what laws.js and words.js say it should be ---------- */

const list = new L.Formulas().build();
const of = (key) => MUSEUM.find((one) => one.key === key);

function expected(key, known = of(key).x.length) {
  const one = of(key);
  const verdict = L.judge(list, one.x.slice(0, known), one.y.slice(0, known));
  const later = [...one.x.slice(known).map((x, k) => ({ x, y: one.y[known + k] })), ...one.later];
  const judged = later.map((each) => [each, verdict.forecast([each.x])[0]]);
  return {
    verdict: W.VERDICTS[verdict.verdict],
    message: W.verdictLine({ verdict: verdict.verdict, top: verdict.top(1) }, list.shapes.length),
    history: `${W.laterLine(judged)} ${one.note}`,
    first: `${W.equation(verdict.top(1)[0])} ${W.percent(verdict.top(1)[0].share)}`,
    at: (x) => W.forecastLine(verdict.forecast([x])[0]),
    later: later.length,
  };
}

/* ---------- what a visitor sees ---------- */

const text = (id) => run(`document.getElementById("${id}").textContent`);
const count = (selector) => run(`document.querySelectorAll("${selector}").length`);
const off = (id) => run(`document.getElementById("${id}").getAttribute("aria-disabled") === "true"`);
const seen = (id) => run(`document.getElementById("${id}").offsetParent !== null`);
const judged = () => until(`document.querySelectorAll("#bars li").length > 0`, "a verdict");
const firstBar = () => run(`[...document.querySelectorAll("#bars li:first-child > span")].slice(0, 2).map((s) => s.textContent).join(" ")`);
const choose = (id, value, event = "change") => run(`{ const c = document.getElementById("${id}");
  c.value = ${JSON.stringify(value)}; c.dispatchEvent(new Event("${event}")); }`);
const visit = async (hash) => {
  await go(hash);
  await judged();
};

describe("the page in a browser", { skip: browser ? false : missing, timeout: 180000 }, () => {
  before(open);
  beforeEach(() => view(900));
  after(close);

  test("first view: the planets of 1766, only its own files, no errors", async () => {
    await visit();
    const wanted = expected("titius");
    assert.equal(await text("verdict"), "Undecided");
    assert.equal(await text("message"), wanted.message);
    assert.equal(await firstBar(), wanted.first);
    assert.equal(await text("known-value"), "6 of 6");
    assert.equal(await text("history"), "");
    assert.equal(await count("#exhibit option"), MUSEUM.length + 1);
    assert.deepEqual([await count("#chart .known"), await count("#chart .later")], [6, 0]);
    assert.deepEqual([await seen("own"), await seen("legend-later")], [false, false]);
    const folder = new URL("./", import.meta.url).href;
    assert.ok(requests.length >= 5, "no requests were seen");
    assert.deepEqual(requests.filter((url) => !url.startsWith(folder) && !url.startsWith("data:") && url !== "about:blank"), []);
    assert.deepEqual(errors, []);
  });

  test("while the list is made, the page counts and can be used", async () => {
    await go();
    await until(`/^Making the list: [\\d,]+ of 1,295,365 formulas\\.$/.test(document.getElementById("message").textContent)`);
    assert.ok(await off("later"));
    await click("#later"); // nothing to show yet
    await click("#ask");
    await choose("exhibit", "balmer");
    await judged();
    assert.equal(await text("verdict"), "Law");
    assert.equal(await count("#chart .later"), 0);
    assert.equal(list.tried, 1295365);
  });

  test("What came later shows the numbers and tells the story", async () => {
    await visit("#numbers=balmer&known=4");
    const wanted = expected("balmer");
    assert.equal(await text("message"), wanted.message);
    await click("#later");
    assert.equal(await count("#chart .later"), 5);
    assert.equal(await text("history"), wanted.history);
    assert.match(wanted.history, /^0 of 5 later numbers lie in the range\. .* very narrow/);
    assert.ok(await off("later") && await seen("legend-later"));
  });

  test("the slider takes numbers away; they become later ones", async () => {
    await visit("#numbers=galileo-free");
    assert.equal(await text("verdict"), "No short formula");
    await choose("known", "5", "input");
    assert.equal(await text("verdict"), "");
    await click("#later"); // it does not wait for the pause of the slider
    const wanted = expected("galileo-free", 5);
    assert.equal(await text("verdict"), wanted.verdict);
    assert.equal(await text("history"), wanted.history);
    assert.equal(await text("known-value"), "5 of 7");
    assert.deepEqual([await count("#chart .known"), await count("#chart .later")], [5, wanted.later]);
    assert.equal(await run("location.hash"), "#numbers=galileo-free&known=5");
  });

  test("every exhibit can be chosen", async () => {
    await visit();
    // The letters are a little larger than usual: other computers have wider ones.
    await run(`{ const s = document.createElement("style"); s.textContent = "#chart text { font-size: 14px }"; document.head.append(s); }`);
    for (const one of MUSEUM) {
      await choose("exhibit", one.key);
      await judged();
      assert.equal(await count("#chart .known"), one.x.length, one.key);
      assert.equal(await text("y-name"), one.y_name);
      assert.equal(await run(`document.querySelectorAll("#sources a")[0].href`), new URL(one.source.split(" ")[0]).href);
      const label = await run(`document.getElementById("chart").getAttribute("aria-label")`);
      assert.ok(label.startsWith(`${one.name}: ${one.y_name}`), label);
      const outside = await run(`{ const box = document.getElementById("chart").getBoundingClientRect();
        [...document.querySelectorAll("#chart text, #chart circle, #chart path")].filter((node) => {
          const b = node.getBoundingClientRect();
          return b.left < box.left - 1 || b.right > box.right + 1 || b.top < box.top - 1 || b.bottom > box.bottom + 1;
        }).map((node) => node.outerHTML.slice(0, 90)) }`);
      assert.deepEqual(outside, [], one.key);
    }
    assert.deepEqual(errors, []);
  });

  test("the chart is read by pointer and by keys", async () => {
    await visit("#numbers=titius&known=6");
    const box = await run(`{ const c = document.getElementById("chart"); c.scrollIntoView({ block: "center" });
      const b = c.getBoundingClientRect(); ({ x: b.x, y: b.y, width: b.width, height: b.height }) }`);
    await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: box.x + box.width - 16, y: box.y + 100 });
    assert.equal(await text("cell"), expected("titius").at(9));
    await click("#later");
    await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: box.x + box.width - 17, y: box.y + 100 });
    await run(`document.getElementById("chart").focus()`);
    await press("ArrowRight", 39); // stays at the last place
    assert.equal(await text("cell"), `${expected("titius").at(9)} Measured: x = 9, y = 4,515.`);
    for (let k = 0; k < 60; k++) await press("ArrowLeft", 37);
    assert.equal(await text("cell"), `${expected("titius").at(1)} Measured: x = 1, y = 57.90.`);
    assert.equal(await count("#chart .cursor"), 1);
  });

  test("any other x", async () => {
    await visit("#numbers=kepler&known=6");
    await choose("at", "19.1913");
    await click("#ask");
    assert.equal(await text("answer"), expected("kepler").at(19.1913));
    await choose("at", "2,5");
    await run(`document.getElementById("at").focus()`);
    await press("Enter", 13);
    assert.equal(await text("answer"), expected("kepler").at(2.5));
    for (const wrong of ["", "-1", "0", "many", "Infinity"]) {
      await choose("at", wrong);
      await click("#ask");
      assert.equal(await text("answer"), "Please give a number greater than 0.", wrong);
    }
  });

  test("your own numbers", async () => {
    await visit();
    await choose("exhibit", "own");
    assert.equal(await text("message"), "Type or paste your numbers.");
    assert.deepEqual([await seen("own"), await seen("known"), await seen("later")], [true, false, false]);
    await choose("at", "3");
    await click("#ask");
    assert.equal(await text("answer"), "There are no judged numbers yet.");
    await click("#example");
    await judged();
    assert.match(await text("message"), /x \* x/);
    await choose("text", "x;y\n1;3\n2;12.01\n3;26.98\n5;75.1\n7;147");
    await click("#judge");
    await judged();
    assert.equal(await text("verdict"), "Law");
    assert.match(await text("message"), /^y = 3\.00\d \* \(x \* x\) has 9\d\.\d% of all\./);
    assert.equal(await count("#chart .known"), 5);
    assert.equal(await run("location.hash"), "#numbers=own");
    await choose("text", "1 2\n2 <b>x</b>\n3 4");
    await click("#judge");
    assert.equal(await text("message"), 'Line 2 must hold two numbers, x and y: "2 <b>x</b>"');
    assert.deepEqual([await count("#bars li"), await count("#chart circle"), await text("verdict")], [0, 0, ""]);
  });

  test("hard numbers of your own give no error", async () => {
    await visit("#numbers=kepler");
    await choose("exhibit", "own");
    for (const lines of ["1 5\n2 5\n3 5", "0.001 1e-9\n1 1\n1000 1e9", "1 1\n1 2\n2 3\n2 4", "2000 3\n2001 9\n2002 1\n2003 8"]) {
      await choose("text", lines);
      await click("#judge");
      await judged();
      assert.ok(["Law", "Undecided", "No short formula"].includes(await text("verdict")), lines);
      assert.equal(await run(`/NaN|Infinity|undefined/.test(document.querySelector("main").innerHTML)`), false, lines);
    }
    assert.deepEqual(errors, []);
  });

  test("addresses: a right one, a broken one, and a new one", async () => {
    await visit("#numbers=boyle&known=99");
    assert.equal(await run("location.hash"), "#numbers=boyle&known=25");
    await visit("#numbers=nothing&known=-3");
    assert.equal(await run("location.hash"), "#numbers=titius&known=6");
    await run(`location.hash = "#numbers=coulomb&known=3"`);
    await until(`document.getElementById("exhibit").value === "coulomb"`);
    await judged();
    assert.equal(await text("known-value"), "3 of 3");
    await click("#later");
    assert.match(await text("history"), /^No later numbers are kept here\. Charles-Augustin/);
    await go("#numbers=own");
    await until(`document.getElementById("own").offsetParent !== null`);
  });

  test("no width needs sideways scrolling, and every control is large enough", async () => {
    for (const width of [320, 375, 560, 768, 1400]) {
      await view(width);
      await visit("#numbers=moseley");
      await click("#later");
      assert.ok(await run("document.documentElement.scrollWidth <= innerWidth"), `${width}`);
      const small = await run(`[...document.querySelectorAll("button, select, input, summary")]
        .filter((node) => node.offsetParent && node.getBoundingClientRect().height < 44).map((node) => node.id)`);
      assert.deepEqual(small, [], `${width}`);
    }
  });

  test("light and dark: text has contrast 4.5, lines and points 3", async () => {
    for (const scheme of ["light", "dark"]) {
      await view(900, { scheme });
      const colours = await run(`{ const style = getComputedStyle(document.documentElement);
        Object.fromEntries(["page", "surface", "ink", "muted", "formula", "later", "edge"]
          .map((key) => [key, style.getPropertyValue("--" + key).trim()])) }`);
      const light = (hex) => [1, 3, 5].map((at) => parseInt(hex.slice(at, at + 2), 16) / 255)
        .map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
        .reduce((sum, v, k) => sum + v * [0.2126, 0.7152, 0.0722][k], 0);
      const contrast = (a, b) => {
        const [dark, bright] = [light(colours[a]), light(colours[b])].sort((p, q) => p - q);
        return (bright + 0.05) / (dark + 0.05);
      };
      for (const ground of ["page", "surface"]) {
        for (const ink of ["ink", "muted"]) assert.ok(contrast(ink, ground) >= 4.5, `${scheme}: ${ink} on ${ground}`);
        for (const line of ["formula", "later", "edge"]) assert.ok(contrast(line, ground) >= 3, `${scheme}: ${line} on ${ground}`);
      }
    }
  });

  test("everything has a name for screen readers", async () => {
    await visit("#numbers=balmer");
    const names = await run(`[...document.querySelectorAll("select, input, textarea, button")].map((node) =>
      node.labels?.[0]?.textContent.trim() || node.textContent.trim())`);
    assert.ok(names.every(Boolean), JSON.stringify(names));
    assert.equal(await run(`document.getElementById("known").getAttribute("aria-valuetext")`), "4 of 4");
    assert.equal(await count("[role=status][aria-live=polite]"), 3);
    assert.equal(await run("document.documentElement.lang"), "en");
  });
});
