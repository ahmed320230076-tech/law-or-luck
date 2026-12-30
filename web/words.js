/* Every sentence that depends on numbers, and the reading of pasted numbers. Nothing here touches the page. */
(function () {
  "use strict";

  const MOST = 60; // numbers of your own
  const SMALL = 0.01; // candidates below this share are not listed

  /* Four digits that count: 30,820  4.735  0.0002451 (as `show` in report.py) */
  function show(value) {
    if (value === 0 || !Number.isFinite(value)) return String(value);
    const size = Math.abs(value);
    if (size >= 1e7 || size < 1e-4) {
      const [digits, power] = value.toExponential(3).split("e");
      return `${digits}e${power[0]}${power.slice(1).padStart(2, "0")}`;
    }
    const digits = 3 - Number(size.toExponential(3).split("e")[1]);
    const rounded = digits < 0 ? Math.round(value / 10 ** -digits) * 10 ** -digits : value;
    const places = Math.max(digits, 0);
    return rounded.toLocaleString("en-US", { minimumFractionDigits: places, maximumFractionDigits: places });
  }

  /* Never 100% or 0% for something that is neither. */
  function percent(share) {
    if (share >= 0.9995) return "over 99.9%";
    return share < 0.0005 ? "under 0.1%" : `${(100 * share).toFixed(1)}%`;
  }

  /* y = 3,646 * (x / (x - (4 / x))) */
  const equation = (row) => `y = ${show(row.unit)} * ${row.name.includes(" ") ? `(${row.name})` : row.name}`;

  const VERDICTS = { law: "Law", undecided: "Undecided", "no short formula": "No short formula" };

  function verdictLine(result, shapes) {
    if (result.verdict === "law") {
      return `${equation(result.top[0])} has ${percent(result.top[0].share)} of all. It stands out among ` +
        `${shapes.toLocaleString("en-US")} formulas. That is no proof.`;
    }
    if (result.verdict === "undecided") return "Several candidates explain the numbers about as well.";
    return "A curve with a free number explains them better than every short formula.";
  }

  /* The bars: [words, share], the formulas first, then all others together, then the rivals that count. */
  function candidates(result, names) {
    const rows = result.top.map((row) => [equation(row), row.share, "formula"]);
    const rest = 1 - result.rivals.reduce((a, b) => a + b, 0) - result.top.reduce((sum, row) => sum + row.share, 0);
    if (rest >= SMALL) rows.push(["all other formulas together", rest, "formula"]);
    const free = names.map((name, k) => [name, result.rivals[k], "rival"]).filter((row) => row[1] >= SMALL);
    return [...rows, ...free.sort((a, b) => b[1] - a[1])];
  }

  const range = (at) => `${show(at.middle)} (90% range: ${show(at.low)} to ${show(at.high)})`;

  function forecastLine(at) {
    const left = at.without >= SMALL ? ` ${percent(at.without)} of the candidates have no value there.` : "";
    return `At x = ${plain(at.x)} the program expects ${range(at)}.${left}`;
  }

  const plain = (x) => String(Number(x.toPrecision(6)));

  /* rows: [the later number { x, y }, its forecast] */
  function laterLine(rows) {
    if (!rows.length) return "No later numbers are kept here.";
    const inside = rows.filter(([{ y }, at]) => at.low <= y && y <= at.high).length;
    const off = Math.max(...rows.map(([{ y }, at]) => Math.abs(y / at.middle - 1)));
    const many = rows.length === 1 ? "The one later number" : `${inside} of ${rows.length} later numbers`;
    const lie = rows.length === 1 ? (inside ? "lies in the range" : "lies outside the range")
      : `${inside === 1 ? "lies" : "lie"} in the range`;
    // Without this a formula that is right to 0.1% would look wrong.
    const wide = Math.max(...rows.map(([, at]) => Math.max(at.high / at.middle, at.middle / at.low) - 1));
    const narrow = inside < rows.length && wide < 0.005 ? ` The range is very narrow: ${distance(wide)} to each side at most.` : "";
    return `${many} ${lie}. ${rows.length === 1 ? "It is" : "The farthest one is"} ${distance(off)} away from the middle.${narrow}`;
  }

  const distance = (off) => (off < 0.001 ? `${(100 * off).toFixed(off < 0.0001 ? 3 : 2)}%` : `${(100 * off).toFixed(off < 0.1 ? 1 : 0)}%`);

  /* Two columns of text to { x, y }, or { problem }. */
  function readNumbers(text) {
    const lines = text.split(/\r?\n/).map((line) => line.trim()).filter(Boolean);
    const x = [], y = [];
    for (const [at, line] of lines.entries()) {
      const cells = line.split(/[\s,;]+/).filter(Boolean);
      const numbers = cells.map(Number);
      if (cells.length !== 2 || !numbers.every(Number.isFinite)) {
        if (at === 0 && cells.length >= 2 && cells.every((cell) => !Number.isFinite(Number(cell)))) continue; // titles
        const shown = line.length > 30 ? `${line.slice(0, 30)}...` : line;
        return { problem: `Line ${at + 1} must hold two numbers, x and y: "${shown}"` };
      }
      if (numbers[0] <= 0 || numbers[1] <= 0) return { problem: `Line ${at + 1}: x and y must be greater than 0.` };
      x.push(numbers[0]);
      y.push(numbers[1]);
    }
    if (x.length < 3) return { problem: "At least three lines are needed." };
    if (x.length > MOST) return { problem: `At most ${MOST} lines are possible here. The command takes longer files.` };
    if (x.every((value) => value === x[0])) return { problem: "All x are the same." };
    return { x, y };
  }

  const api = { MOST, VERDICTS, show, percent, equation, verdictLine, candidates, forecastLine, laterLine, readNumbers, plain };
  if (typeof module === "object") module.exports = api;
  else globalThis.Words = api;
})();
