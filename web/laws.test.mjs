// laws.js against the Python program (fixtures.json), and the sentences of words.js.
// Run with: node --test web/laws.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { describe, test } from "node:test";

const require = createRequire(import.meta.url);
const L = require("./laws.js");
const W = require("./words.js");
const MUSEUM = require("./museum.js");
const known = JSON.parse(readFileSync(new URL("./fixtures.json", import.meta.url), "utf8"));

const list = new L.Formulas().build();
const close = (a, b, part, what) => assert.ok(Math.abs(a - b) <= part * Math.max(Math.abs(b), 1e-12), `${what}: ${a}, not ${b}`);
const near = (a, b, far, what) => assert.ok(Math.abs(a - b) <= far, `${what}: ${a}, not ${b}`);

function sameList(ours, theirs) {
  assert.deepEqual([ours.tried, ours.different, ours.perLength], [theirs.tried, theirs.different, theirs.per_length]);
  assert.equal(ours.shapes.length, ours.perLength.reduce((a, b) => a + b));
  for (const [k, name] of theirs.names) assert.equal(ours.name(k), name);
}

describe("the list", () => {
  test("the same formulas as in Python, in the same order, with the same names", () => sameList(list, known.list));

  test("the same with other signs and numbers", () => sameList(new L.Formulas(4, [1, 2, 3], "+-*/").build(), known.few));

  test("it can be made in small steps", () => {
    const slow = new L.Formulas(4);
    let steps = 0, tried = 0;
    for (const now of slow.steps()) {
      assert.ok(now > tried);
      tried = now;
      steps++;
    }
    assert.ok(steps >= 5, `${steps} steps`);
    assert.deepEqual(slow.perLength, list.perLength.slice(0, 4));
  });

  test("a value is what the name says", () => {
    for (let s = 0; s < list.shapes.length; s += 997) {
      const value = list.value(list.shapes[s], 2.7);
      const said = Function("x", `return ${list.name(s).replaceAll("^", "**")}`)(2.7);
      if (Number.isFinite(said)) close(value, said, 1e-9, list.name(s));
      else assert.ok(!Number.isFinite(value), list.name(s));
    }
  });

  test("1 ^ infinity is 1, as in Python", () => {
    assert.equal(L.apply(4, 1, Infinity), 1);
    assert.equal(L.apply(4, 1, NaN), 1);
    assert.equal(L.apply(4, -1, -Infinity), 1);
    assert.ok(Number.isNaN(L.apply(4, -2, 0.5)));
  });
});

describe("the parts of the race", () => {
  test("the t distribution", () => {
    for (const [t, free, p] of known.student) {
      near(L.student(t, free), p, 1e-10, `t = ${t}, ${free}`);
      const table = L.studentTable(free);
      const at = (t / Math.sqrt(t * t + free) + 1) * 4096, whole = Math.floor(at);
      near(table[whole] + (at - whole) * (table[whole + 1] - table[whole]), p, 1e-6, `table: t = ${t}, ${free}`);
    }
    close(L.student(1, 1), 0.75, 1e-12, "one degree of freedom");
  });

  test("eigenvectors", () => {
    const matrix = [[2, 1, 0.5], [1, 3, -0.2], [0.5, -0.2, 1]];
    const { values, vectors } = L.eigen(matrix);
    vectors.forEach((v, k) => matrix.forEach((row, i) =>
      near(row.reduce((sum, a, j) => sum + a * v[j], 0), values[k] * v[i], 1e-12, "A v = value * v")));
    for (const a of [0, 1, 2]) {
      for (const b of [0, 1, 2]) near(vectors[a].reduce((sum, v, i) => sum + v * vectors[b][i], 0), Number(a === b), 1e-12, "turned");
    }
  });

  test("a rival finds its own curve", () => {
    const x = [1, 2, 3.5, 5, 8];
    const [power, growth, line, hyperbola] = L.rivals(x);
    const best = (rival, y) => {
      const z = y.map(Math.log), middle = z.reduce((a, b) => a + b) / z.length;
      return rival.places(z.map((v) => v - middle)).reduce((a, b) => (b.S < a.S ? b : a)).g;
    };
    near(best(power, x.map((v) => 7 * v ** 1.234)), 1.234, 1e-6, "power");
    near(best(growth, x.map((v) => 7 * Math.exp(0.3 * v))), 0.3 * 7, 1e-6, "growth"); // over the whole range of 7
    near(best(line, x.map((v) => 3 + 2 * v)), Math.log(19 / 5), 1e-6, "line");
    near(best(hyperbola, x.map((v) => 1 / (3 + 2 * v))), -Math.log(19 / 5), 1e-6, "hyperbola");
  });
});

describe("the verdicts are those of the Python program", () => {
  for (const one of known.cases) {
    test(`${one.key}, ${one.known} numbers`, () => {
      const exhibit = MUSEUM.find((e) => e.key === one.key);
      const ours = L.judge(list, exhibit.x.slice(0, one.known), exhibit.y.slice(0, one.known));
      assert.equal(ours.verdict, one.verdict);
      assert.equal(ours.inRace, one.in_race);
      const sum = ours.shares.reduce((a, b) => a + b, 0) + ours.rivals.reduce((a, b) => a + b, 0);
      near(sum, 1, 1e-9, "all shares together");
      ours.top(3).forEach((row, k) => {
        const [name, share, unit, error] = one.top[k];
        assert.equal(row.name, name);
        near(row.share, share, 1e-6, `share of ${name}`);
        close(row.unit, unit, 1e-8, `unit of ${name}`);
        close(row.error, error, 1e-5, `error of ${name}`);
      });
      one.rivals.forEach((share, k) => near(ours.rivals[k], share, 1e-6, L.NAMES[k]));
      ours.forecast(one.new).forEach((at, k) => {
        const [low, middle, high, without] = one.forecast[k];
        assert.equal(at.x, one.new[k] * 1);
        // Where nearly nothing is known about a place, the range is wide and one step of the sample can move its ends.
        const part = Math.max(1e-4, 2e-3 * Math.log(high / low));
        for (const [end, value] of [["low", low], ["middle", middle], ["high", high]]) close(at[end], value, part, `${end} at ${at.x}`);
        near(at.without, without, 1e-3, "without a value");
      });
    });
  }
});

describe("the words", () => {
  test("numbers with four digits that count", () => {
    const said = [30822.5, 4.7354, 0.00024514, 3645.62, 12345678, 0.00001234, 0, 9999.6, 57.9, -1341.55, 1e-30];
    assert.deepEqual(said.map(W.show),
      ["30,820", "4.735", "0.0002451", "3,646", "1.235e+07", "1.234e-05", "0", "10,000", "57.90", "-1,342", "1.000e-30"]);
  });

  test("percent is never 100% or 0% for something that is neither", () => {
    assert.deepEqual([1, 0.9995, 0.9994, 0.4335, 0.0005, 0.0004].map(W.percent),
      ["over 99.9%", "over 99.9%", "99.9%", "43.4%", "0.1%", "under 0.1%"]);
  });

  const row = (name, share, unit = 2) => ({ name, share, unit });

  test("verdicts", () => {
    const say = (verdict, top) => W.verdictLine({ verdict, top }, 223063);
    assert.equal(say("law", [row("x * x", 0.973)]),
      "y = 2.000 * (x * x) has 97.3% of all. It stands out among 223,063 formulas. That is no proof.");
    assert.equal(say("law", [row("x", 0.95)]).slice(0, 13), "y = 2.000 * x");
    assert.equal(say("undecided", []), "Several candidates explain the numbers about as well.");
    assert.equal(say("no short formula", []), "A curve with a free number explains them better than every short formula.");
    assert.deepEqual([L.LAW, L.UNDECIDED, L.NO_FORMULA].map((v) => W.VERDICTS[v]), ["Law", "Undecided", "No short formula"]);
  });

  test("the bars: formulas, all others, then the rivals that count, the likeliest first", () => {
    const rows = W.candidates({ top: [row("x", 0.3), row("1 / x", 0.1)], rivals: [0.05, 0.005, 0.2, 0, 0] }, L.NAMES);
    assert.deepEqual(rows.map(([words, , kind]) => [words, kind]), [["y = 2.000 * x", "formula"], ["y = 2.000 * (1 / x)", "formula"],
      ["all other formulas together", "formula"], ["any line", "rival"], ["any power", "rival"]]);
    near(rows[2][1], 0.345, 1e-12, "the rest");
    assert.equal(W.candidates({ top: [row("x", 0.995)], rivals: [0.005, 0, 0, 0, 0] }, L.NAMES).length, 1);
  });

  const at = (x, low, middle, high, without = 0) => ({ x, low, middle, high, without });

  test("forecasts", () => {
    assert.equal(W.forecastLine(at(8, 1552, 2404.8, 3640.7)),
      "At x = 8 the program expects 2,405 (90% range: 1,552 to 3,641).");
    assert.match(W.forecastLine(at(1 / 3, 1, 2, 3, 0.25)), /^At x = 0\.333333 .* 25\.0% of the candidates have no value there\.$/);
  });

  test("the later numbers: none, one, many", () => {
    const pair = (y, low, middle, high) => [{ x: 1, y }, at(1, low, middle, high)];
    assert.equal(W.laterLine([]), "No later numbers are kept here.");
    assert.equal(W.laterLine([pair(11, 9, 10, 12)]), "The one later number lies in the range. It is 10% away from the middle.");
    assert.equal(W.laterLine([pair(13, 9, 10, 12)]), "The one later number lies outside the range. It is 30% away from the middle.");
    assert.equal(W.laterLine([pair(11, 9, 10, 12), pair(20, 9, 10, 12)]),
      "1 of 2 later numbers lies in the range. The farthest one is 100% away from the middle.");
    assert.equal(W.laterLine([pair(10.005, 9.999, 10, 10.001), pair(10, 9.999, 10, 10.001), pair(10, 9, 10, 11)]),
      "2 of 3 later numbers lie in the range. The farthest one is 0.05% away from the middle.");
    assert.equal(W.laterLine([pair(10.005, 9.999, 10, 10.001), pair(10, 9.999, 10, 10.001)]),
      "1 of 2 later numbers lies in the range. The farthest one is 0.05% away from the middle. " +
      "The range is very narrow: 0.01% to each side at most.");
    assert.match(W.laterLine([pair(12, 12, 10, 9)]), /outside/);
    assert.match(W.laterLine([pair(9, 9, 10, 12), pair(12, 9, 10, 12)]), /^2 of 2/); // the ends belong to the range
    assert.match(W.laterLine([pair(10.5, 9, 10, 12)]), / 5\.0% away/);
  });

  test("pasted numbers", () => {
    const good = { x: [1, 2, 3], y: [4, 5.5, 60] };
    for (const text of ["1 4\n2 5.5\n3 60", "1\t4\r\n2\t5.5\r\n3\t60\r\n", "x,y\n1,4\n2,5.5\n3,6e1", " 1 ; 4 \n\n2;5.5\n3; 60"]) {
      assert.deepEqual(W.readNumbers(text), good, JSON.stringify(text));
    }
    const problem = (text) => W.readNumbers(text).problem;
    assert.equal(problem(""), "At least three lines are needed.");
    assert.equal(problem("1 2\n2 3"), "At least three lines are needed.");
    assert.equal(problem("1 2\n2 three\n3 4"), 'Line 2 must hold two numbers, x and y: "2 three"');
    assert.equal(problem("1 2 3\n2 3 4\n3 4 5"), 'Line 1 must hold two numbers, x and y: "1 2 3"');
    assert.match(problem(`1 2\n${"9 ".repeat(40)}`), /^Line 2 .*\.\.\."$/);
    assert.equal(problem("1 2\n0 3\n3 4"), "Line 2: x and y must be greater than 0.");
    assert.equal(problem("1 2\n2 -3\n3 4"), "Line 2: x and y must be greater than 0.");
    assert.equal(problem("2 2\n2 3\n2 4"), "All x are the same.");
    assert.equal(problem("1 2\nInfinity 3\n3 4")?.slice(0, 6), "Line 2");
    const many = (count) => Array.from({ length: count }, (_, k) => `${k + 1} ${k + 2}`).join("\n");
    assert.equal(W.readNumbers(many(60)).x.length, 60);
    assert.equal(problem(many(61)), "At most 60 lines are possible here. The command takes longer files.");
  });
});
