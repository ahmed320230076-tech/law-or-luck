/* The whole method, the same as in src/laworluck (formulas.py, rivals.py, race.py). Nothing here touches the page. */
(function () {
  "use strict";

  /* ---------- the list of all short formulas ---------- */

  const SIGNS = "+-*/^";
  const X = 5, NUMBER = 6; // the kinds of a formula of length 1; all others are a place in SIGNS
  const SIZES_OF_PLACES = [0.417022, 3.720324, 1.114375, 2.302333, 1.846756, 0.692339, 4.18626, 2.845561];
  const ANGLES = [ // all digits, else some values lie exactly on a border of the rounding
    0.3141592653589793, -0.4226182617406994, 0.1736481776669303, 0.5446390350150271,
    -0.224951054343865, 0.484809620246337, -0.3583679495453002, 0.0871557427476582,
  ];
  const P = SIZES_OF_PLACES.length;
  const DIGITS = 1e8;
  const LARGEST = 1e100;
  const STEP = 4096; // so many formulas between two looks at the clock

  /* a sign b for real numbers. 1 ^ anything is 1, as in Python; JavaScript says NaN for 1 ^ infinity. */
  function apply(kind, a, b) {
    switch (kind) {
      case 0: return a + b;
      case 1: return a - b;
      case 2: return a * b;
      case 3: return a / b;
      default:
        if (a === 1 || (a === -1 && Math.abs(b) === Infinity)) return 1;
        return a ** b;
    }
  }

  /* A set of 64-bit marks in two halves, with free slots that hold 0. */
  class Marks {
    constructor(bits) {
      this.mask = 2 ** bits - 1;
      this.a = new Int32Array(2 ** bits);
      this.b = new Int32Array(2 ** bits);
    }

    /* Put a mark in. True if it was not there. */
    add(high, low) {
      const first = high || 1;
      let at = (first ^ (low >>> 7)) & this.mask;
      while (this.a[at] !== 0) {
        if (this.a[at] === first && this.b[at] === low) return false;
        at = (at + 1) & this.mask;
      }
      this.a[at] = first;
      this.b[at] = low;
      return true;
    }
  }

  /* One more number goes into a mark. */
  function mix(mark, value, factor) {
    const mixed = Math.imul(mark ^ value, factor);
    return Math.imul(mixed ^ (mixed >>> 15), 0x2c1b3c6d) ^ (mixed >>> 12);
  }

  /* Rounded in two ways, one shifted by a half: values on both sides of a border in one way are safe in the other.
     No border lies at 0, where many values are. */
  class Seen {
    constructor(bits) {
      this.ways = [new Marks(bits), new Marks(bits)];
    }

    isNew(row) {
      let fresh = true;
      for (let way = 0; way < 2; way++) {
        let high = 0x5bd1e995, low = 7;
        for (let k = 0; k < 2 * P; k++) {
          const value = Math.floor(row[k] * DIGITS + 0.25 + way / 2);
          const small = value | 0, large = Math.floor(value / 4294967296) | 0;
          high = mix(mix(high, small, 0x85ebca6b), large, 0xc2b2ae35);
          low = mix(mix(low, small, 0x9e3779b1), large, 0x27d4eb2f);
        }
        if (!this.ways[way].add(high | 0, low | 0)) fresh = false;
      }
      return fresh;
    }
  }

  /* (a + bi) ^ n by multiplying, as numpy does it: 28 ^ 4 comes out exactly. */
  function wholePower(a, b, n, out) {
    let re = 1, im = 0;
    for (let left = Math.abs(n); left > 0; left >>= 1) {
      if (left & 1) [re, im] = [re * a - im * b, re * b + im * a];
      [a, b] = [a * a - b * b, 2 * a * b];
    }
    if (n < 0) complex(3, 1, 0, re, im, out);
    else [out[0], out[1]] = [re, im];
  }

  /* re + i im = A sign B, for the values at one test place. */
  function complex(kind, a, b, c, d, out) {
    if (kind === 0) { out[0] = a + c; out[1] = b + d; return; }
    if (kind === 1) { out[0] = a - c; out[1] = b - d; return; }
    if (kind === 2) { out[0] = a * c - b * d; out[1] = a * d + b * c; return; }
    if (kind === 3) {
      if (Math.abs(c) >= Math.abs(d)) {
        const r = d / c, s = c + d * r;
        out[0] = (a + b * r) / s;
        out[1] = (b - a * r) / s;
      } else {
        const r = c / d, s = c * r + d;
        out[0] = (a * r + b) / s;
        out[1] = (b * r - a) / s;
      }
      return;
    }
    if (d === 0 && Number.isInteger(c) && Math.abs(c) < 100) { wholePower(a, b, c, out); return; }
    const size = Math.log(Math.hypot(a, b)), angle = Math.atan2(b, a);
    const grown = Math.exp(c * size - d * angle), turned = d * size + c * angle;
    out[0] = grown * Math.cos(turned);
    out[1] = grown * Math.sin(turned);
  }

  class Formulas {
    constructor(length = 5, numbers = [1, 2, 3, 4], signs = SIGNS) {
      Object.assign(this, { length, numbers, signs });
      this.tried = this.different = this.count = 0;
      this.start = [0]; // where the formulas of each length begin
      this.perLength = [];
      this.kind = new Uint8Array(1024);
      this.left = new Int32Array(1024);
      this.right = new Int32Array(1024);
      this.values = new Float64Array(1024 * 2 * P);
      this.shapes = [];
      this.lengthOf = [];
    }

    /* Takes one step after the other; between them the page can draw. */
    *steps() {
      const bits = this.length > 4 ? 20 : 17;
      this.seen = new Seen(bits);
      this.seenShapes = new Seen(bits);
      this.w = new Float64Array(2 * P);
      this.row = new Float64Array(2 * P);
      for (let n = 1; n <= this.length; n++) {
        const before = this.shapes.length;
        if (n === 1) this.leaves();
        else yield* this.pairs(n);
        this.start.push(this.count);
        this.perLength.push(this.shapes.length - before);
      }
      this.seen = this.seenShapes = this.values = null; // tens of megabytes, not needed any more
      this.shapes = Int32Array.from(this.shapes);
      this.lengthOf = Uint8Array.from(this.lengthOf);
    }

    build() {
      for (const _ of this.steps());
      return this;
    }

    leaves() {
      for (const number of this.numbers) {
        for (let k = 0; k < P; k++) { this.w[2 * k] = number; this.w[2 * k + 1] = 0; }
        this.offer(NUMBER, number, 0, 1);
      }
      for (let k = 0; k < P; k++) {
        const angle = 0.01 * ANGLES[k];
        this.w[2 * k] = SIZES_OF_PLACES[k] * Math.cos(angle);
        this.w[2 * k + 1] = SIZES_OF_PLACES[k] * Math.sin(angle);
      }
      this.offer(X, 0, 0, 1);
    }

    /* All A sign B with together n numbers and x's, in the order of formulas.py: it decides about the names. */
    *pairs(n) {
      let left = STEP;
      for (let a = 1; a <= n >> 1; a++) {
        const [i0, i1, j0, j1] = [this.start[a - 1], this.start[a], this.start[n - a - 1], this.start[n - a]];
        for (const sign of this.signs) {
          const kind = SIGNS.indexOf(sign);
          for (let turned = 0; turned <= ("-/^".includes(sign) ? 1 : 0); turned++) {
            for (let i = i0; i < i1; i++) {
              for (let j = 2 * a === n ? i : j0; j < j1; j++) {
                if (turned) this.pair(kind, j, i, n);
                else this.pair(kind, i, j, n);
                if (--left === 0) {
                  left = STEP;
                  yield this.tried;
                }
              }
            }
          }
        }
      }
    }

    pair(kind, i, j, n) {
      const { values, w } = this, out = this.pairOut ??= [0, 0];
      for (let k = 0, I = 2 * P * i, J = 2 * P * j; k < 2 * P; k += 2) {
        complex(kind, values[I + k], values[I + k + 1], values[J + k], values[J + k + 1], out);
        w[k] = out[0];
        w[k + 1] = out[1];
      }
      this.offer(kind, i, j, n);
    }

    /* Keep the formula with the values w if it is new. Of the last length only one for each shape is kept. */
    offer(kind, left, right, n) {
      this.tried++;
      const { w, row } = this;
      for (let k = 0; k < P; k++) {
        const size = Math.hypot(w[2 * k], w[2 * k + 1]);
        if (!(size < LARGEST && size > 1 / LARGEST)) return;
        row[k] = Math.log(size);
        row[P + k] = turn(Math.atan2(w[2 * k + 1], w[2 * k]));
      }
      if (!this.seen.isNew(row)) return;
      this.different++;
      const out = this.pairOut ??= [0, 0];
      for (let k = 0; k < P; k++) { // compared with the value at the first place
        complex(3, w[2 * k], w[2 * k + 1], w[0], w[1], out);
        row[k] = Math.log(Math.hypot(out[0], out[1]));
        row[P + k] = turn(Math.atan2(out[1], out[0]));
      }
      const shape = this.seenShapes.isNew(row);
      if (n === this.length && !shape) return;
      this.keep(kind, left, right, n < this.length);
      if (shape) {
        this.shapes.push(this.count - 1);
        this.lengthOf.push(n);
      }
    }

    keep(kind, left, right, withValues) {
      if (this.count === this.kind.length) {
        for (const name of ["kind", "left", "right"]) this[name] = longer(this[name]);
      }
      if (withValues) {
        if ((this.count + 1) * 2 * P > this.values.length) this.values = longer(this.values);
        this.values.set(this.w, this.count * 2 * P);
      }
      this.kind[this.count] = kind;
      this.left[this.count] = left;
      this.right[this.count++] = right;
    }

    /* The value of one formula at one x. */
    value(k, x) {
      const kind = this.kind[k];
      if (kind === X) return x;
      if (kind === NUMBER) return this.left[k];
      return apply(kind, this.value(this.left[k], x), this.value(this.right[k], x));
    }

    nameOf(k, outer = false) {
      const kind = this.kind[k];
      if (kind === X) return "x";
      if (kind === NUMBER) return String(this.left[k]);
      const text = `${this.nameOf(this.left[k])} ${SIGNS[kind]} ${this.nameOf(this.right[k])}`;
      return outer ? text : `(${text})`;
    }

    name(shape) {
      return this.nameOf(this.shapes[shape], true);
    }
  }

  function longer(array) {
    const out = new array.constructor(2 * array.length);
    out.set(array);
    return out;
  }

  /* Angles from just above -pi to pi: -pi is the same as pi. */
  const turn = (angle) => (angle < 1e-7 - Math.PI ? angle + 2 * Math.PI : angle);

  /* ---------- the t distribution ---------- */

  /* P(T <= t) for a whole number of degrees of freedom: a finite sum (Abramowitz and Stegun 26.7.3 and 26.7.4). */
  function student(t, free) {
    const angle = Math.atan2(t, Math.sqrt(free));
    const cos = Math.cos(angle), sin = Math.sin(angle);
    let term = free % 2 ? cos : 1, sum = free === 1 ? 0 : term;
    for (let k = free % 2 ? 3 : 2; k <= free - 2; k += 2) {
      term *= (cos * cos * (k - 1)) / k;
      sum += term;
    }
    const inside = free % 2 ? (2 / Math.PI) * (angle + sin * sum) : sin * sum;
    return 0.5 + inside / 2;
  }

  const TABLE = 8192;
  const tables = new Map();

  /* The same as a table over t / sqrt(t^2 + free), which runs from -1 to 1: a forecast needs millions of values. */
  function studentTable(free) {
    if (!tables.has(free)) {
      const table = new Float64Array(TABLE + 2);
      for (let k = 0; k <= TABLE; k++) {
        const v = (2 * k) / TABLE - 1;
        table[k] = Math.abs(v) === 1 ? (v + 1) / 2 : student(v * Math.sqrt(free / (1 - v * v)), free);
      }
      table[TABLE + 1] = 1;
      tables.set(free, table);
    }
    return tables.get(free);
  }

  /* ---------- the rivals ---------- */

  const SMALLEST = 1e-13;
  const STEEPEST = 6;
  const CHANGE = Math.log(1000);
  const FARTHEST = 600;
  const LENGTHS = [0.1, 0.2, 0.4, 0.8, 1.6, 3.2];
  const SIZES = Array.from({ length: 13 }, (_, k) => 10 ** (k / 2));
  const LEAST = 1e-7;
  const NAMES = ["any power", "any growth", "any line", "any hyperbola", "any smooth curve"];

  const mean = (list) => list.reduce((sum, value) => sum + value, 0) / list.length;
  const range = (list) => Math.max(...list) - Math.min(...list);

  /* ln of the straight line that is 1 at s = 0 and e^g at s = 1, counted from the end with the smaller value. */
  function line(g, s) {
    return g >= 0 ? Math.log1p(Math.expm1(g) * s) : g + Math.log1p(Math.expm1(-g) * (1 - s));
  }

  /* Curves with one free number g from -most to most, every g equally likely. */
  class OneNumber {
    constructor(name, x, curve, most) {
      Object.assign(this, { name, x, curve, most });
    }

    /* [g, sum of squared errors, mean of the curve] */
    errors(g, z) {
      const curve = this.x.map((x) => this.curve(g, x));
      const middle = mean(curve);
      const S = curve.reduce((sum, value, k) => sum + (value - middle - z[k]) ** 2, 0);
      return [g, Math.max(S, SMALLEST), middle];
    }

    /* The integral over g as a sum: 801 even places, and 8 finer and finer grids around the best. */
    places(z) {
      const most = this.most ?? Math.min(Math.max(CHANGE, 2 * range(z)), FARTHEST);
      const rows = Array.from({ length: 801 }, (_, k) => this.errors(-most + (2 * most * k) / 800, z));
      let best = rows.reduce((a, b) => (b[1] < a[1] ? b : a));
      for (let round = 0, reach = 0.5; round < 8; round++, reach /= 6) {
        const middle = best[0];
        for (let k = 0; k <= 160; k++) {
          const g = Math.max(-most, Math.min(most, middle - reach + (reach * k) / 80));
          const row = this.errors(g, z);
          rows.push(row);
          if (row[1] < best[1]) best = row;
        }
      }
      rows.sort((a, b) => a[0] - b[0]);
      const power = (z.length - 1) / 2;
      return rows.map(([g, S, middle], k) => {
        const width = (rows[Math.min(k + 1, rows.length - 1)][0] - rows[Math.max(k - 1, 0)][0]) / 2;
        return { g, S, middle, log: -power * Math.log(S) + Math.log(width / (2 * most)) };
      });
    }

    weight(z) {
      return logSum(this.places(z).map((row) => row.log));
    }

    /* t distributions of ln y at the new x: { weight, places, widths }. */
    forecast(z, news) {
      const rows = this.places(z), n = z.length;
      const total = logSum(rows.map((row) => row.log));
      return rows.map((row) => ({ ...row, weight: Math.exp(row.log - total) })).filter((row) => row.weight > LEAST)
        .map(({ g, S, middle, weight }) => ({
          weight,
          places: news.map((x) => this.curve(g, x) - middle),
          widths: news.map(() => Math.sqrt((S / (n - 1)) * (1 + 1 / n))),
        }));
    }
  }

  function logSum(logs) {
    const top = logs.reduce((a, b) => Math.max(a, b), -Infinity);
    return top + Math.log(logs.reduce((sum, value) => sum + Math.exp(value - top), 0));
  }

  /* Eigenvalues and eigenvectors (rows) of a symmetric matrix, by turning pairs of axes (Jacobi). */
  function eigen(matrix) {
    const A = matrix.map((row) => Float64Array.from(row)), n = A.length;
    const V = A.map((_, i) => Float64Array.from({ length: n }, (_, j) => Number(i === j)));
    for (let round = 0; round < 60; round++) {
      let largest = 0;
      for (let p = 0; p < n; p++) {
        for (let q = p + 1; q < n; q++) {
          largest = Math.max(largest, Math.abs(A[p][q]));
          if (Math.abs(A[p][q]) > 1e-18) rotate(A, V, p, q);
        }
      }
      if (largest < 1e-17) break;
    }
    return { values: A.map((row, i) => row[i]), vectors: V };
  }

  function rotate(A, V, p, q) {
    const slope = (A[q][q] - A[p][p]) / (2 * A[p][q]);
    const t = (slope >= 0 ? 1 : -1) / (Math.abs(slope) + Math.sqrt(slope * slope + 1));
    const c = 1 / Math.sqrt(t * t + 1), s = t * c;
    const turnRows = (M) => {
      const a = M[p], b = M[q];
      for (let k = 0; k < a.length; k++) {
        const u = a[k], v = b[k];
        a[k] = c * u - s * v;
        b[k] = s * u + c * v;
      }
    };
    turnRows(A);
    for (const row of A) {
      const u = row[p], v = row[q];
      row[p] = c * u - s * v;
      row[q] = s * u + c * v;
    }
    turnRows(V);
  }

  const dot = (a, b) => a.reduce((sum, value, k) => sum + value * b[k], 0);

  /* Any smooth curve: 156 Gaussian processes for ln y (over x or ln x, 6 lengths, 13 sizes), all equally likely. */
  class Smooth {
    constructor(x) {
      this.name = NAMES[4];
      this.x = x;
      this.kinds = [];
      for (const scale of [(v) => v, Math.log]) {
        const t = x.map(scale), span = range(t);
        for (const length of LENGTHS) {
          const alike = (a) => t.map((b) => Math.exp(-(((scale(a) - b) / span) ** 2) / (2 * length ** 2)));
          const { values, vectors } = eigen(x.map(alike));
          const ones = vectors.map((row) => row.reduce((a, b) => a + b, 0));
          const parts = SIZES.map((size) => {
            const k = values.map((value) => 1 + size ** 2 * Math.max(value, 0));
            const middle = ones.reduce((sum, one, i) => sum + one ** 2 / k[i], 0);
            const logs = k.reduce((sum, value) => sum + Math.log(value), 0);
            return { size, k, middle, base: 0.5 * (Math.log(x.length) - Math.log(middle) - logs) };
          });
          this.kinds.push({ alike, vectors, ones, parts });
        }
      }
    }

    fits(z) {
      return this.kinds.flatMap((kind) => {
        const turned = kind.vectors.map((row) => dot(row, z));
        return kind.parts.map((part) => {
          let across = 0, S = 0;
          for (let i = 0; i < z.length; i++) {
            across += (kind.ones[i] * turned[i]) / part.k[i];
            S += turned[i] ** 2 / part.k[i];
          }
          S = Math.max(S - across ** 2 / part.middle, SMALLEST);
          const log = part.base - ((z.length - 1) / 2) * Math.log(S);
          return { ...part, kind, turned, S, log, constant: across / part.middle };
        });
      });
    }

    weight(z) {
      const logs = this.fits(z).map((fit) => fit.log);
      return logSum(logs) - Math.log(logs.length);
    }

    forecast(z, news) {
      const fits = this.fits(z), total = logSum(fits.map((fit) => fit.log));
      const alike = new Map(this.kinds.map((kind) => {
        const turnedNews = news.map((x) => {
          const near = kind.alike(x);
          return kind.vectors.map((row) => dot(row, near));
        });
        return [kind, turnedNews];
      }));
      return fits.map((fit) => ({ ...fit, weight: Math.exp(fit.log - total) })).filter((fit) => fit.weight > LEAST)
        .map((fit) => {
          const { kind, k, size, constant, turned } = fit;
          const places = [], widths = [];
          for (const near of alike.get(kind)) {
            let place = constant, spread = 1 + size ** 2, one = 1;
            for (let i = 0; i < k.length; i++) {
              const pull = size ** 2 * near[i];
              place += (pull * (turned[i] - constant * kind.ones[i])) / k[i];
              spread -= pull ** 2 / k[i];
              one -= (pull * kind.ones[i]) / k[i];
            }
            places.push(place);
            widths.push(Math.sqrt((fit.S / (z.length - 1)) * Math.max(spread + one ** 2 / fit.middle, 1)));
          }
          return { weight: fit.weight, places, widths };
        });
    }
  }

  function rivals(x) {
    const low = Math.min(...x), span = range(x), part = (v) => (v - low) / span;
    return [
      new OneNumber(NAMES[0], x, (g, v) => g * Math.log(v), STEEPEST),
      new OneNumber(NAMES[1], x, (g, v) => g * part(v)),
      new OneNumber(NAMES[2], x, (g, v) => line(g, part(v))),
      new OneNumber(NAMES[3], x, (g, v) => -line(-g, part(v))),
      new Smooth(x),
    ];
  }

  /* ---------- the race ---------- */

  const SURE = 0.9;
  const LAW = "law", NO_FORMULA = "no short formula", UNDECIDED = "undecided";
  const ONE_BY_ONE = 400, SAMPLE = 1200;
  const NO_WEIGHT = 1e-15; // a formula with a smaller share is not even looked at in a forecast

  /* x: at least three numbers above 0, not all the same. y: all above 0. */
  class Verdict {
    constructor(formulas, x, y) {
      Object.assign(this, { formulas, x, n: x.length });
      const z = y.map((value) => Math.log(value));
      this.centre = mean(z);
      this.z = z.map((value) => value - this.centre);
      this.rivalCurves = rivals(x);
      this.compare();
      const free = this.rivalCurves.map((rival) => rival.weight(this.z) + Math.log(0.5 / 5));
      const top = Math.max(this.best, ...free);
      let total = free.reduce((sum, value) => sum + Math.exp(value - top), 0);
      for (let k = 0; k < this.shares.length; k++) total += this.shares[k] = Math.exp(this.shares[k] - top);
      for (let k = 0; k < this.shares.length; k++) this.shares[k] /= total;
      this.rivals = free.map((value) => Math.exp(value - top) / total);
      this.order = [];
      this.shares.forEach((share, k) => share > NO_WEIGHT && this.order.push(k));
      this.order.sort((a, b) => this.shares[b] - this.shares[a] || a - b);
      this.share = this.order.length ? this.shares[this.order[0]] : 0;
      const free90 = this.rivals.reduce((a, b) => a + b, 0) >= SURE;
      this.verdict = this.share >= SURE ? LAW : free90 ? NO_FORMULA : UNDECIDED;
    }

    /* For every shape: the sum of squared errors, the mean of its logs, and ln of its weight (in `shares`). */
    compare() {
      const { formulas: F, x, n, z } = this;
      const many = F.shapes.length, shorter = F.start.at(-2);
      const V = new Float64Array(shorter * n);
      const chance = F.perLength.map((count) => Math.log(0.5 / F.length / count));
      this.S = new Float64Array(many).fill(NaN); // NaN: not in the race
      this.middle = new Float64Array(many);
      this.positive = new Uint8Array(many);
      this.shares = new Float64Array(many).fill(-Infinity);
      this.best = -Infinity;
      this.inRace = 0;
      for (let k = 0; k < shorter; k++) this.workOut(k, V, V, k * n);
      const w = new Float64Array(n), logs = new Float64Array(n);
      for (let s = 0; s < many; s++) {
        const k = F.shapes[s];
        if (k < shorter) for (let i = 0; i < n; i++) w[i] = V[k * n + i];
        else this.workOut(k, V, w, 0);
        const up = w[0] > 0;
        let sum = 0, good = true;
        for (let i = 0; i < n && good; i++) {
          good = w[i] !== 0 && Number.isFinite(w[i]) && w[i] > 0 === up; // the numbers have one sign, so must they
          sum += logs[i] = Math.log(Math.abs(w[i]));
        }
        if (!good) continue;
        const middle = sum / n;
        let S = 0;
        for (let i = 0; i < n; i++) S += (logs[i] - middle - z[i]) ** 2;
        S = Math.max(S, SMALLEST);
        this.inRace++;
        this.S[s] = S;
        this.middle[s] = middle;
        this.positive[s] = up;
        this.shares[s] = chance[F.lengthOf[s] - 1] - ((n - 1) / 2) * Math.log(S);
        if (this.shares[s] > this.best) this.best = this.shares[s];
      }
    }

    /* The values of formula k at every x, from the values V of its two parts. */
    workOut(k, V, out, at) {
      const { formulas: F, x, n } = this, kind = F.kind[k];
      const I = F.left[k] * n, J = F.right[k] * n;
      for (let i = 0; i < n; i++) {
        out[at + i] = kind === X ? x[i] : kind === NUMBER ? F.left[k] : apply(kind, V[I + i], V[J + i]);
      }
    }

    top(many) {
      return this.order.slice(0, many).map((k) => this.row(k));
    }

    row(k) {
      const unit = (this.positive[k] ? 1 : -1) * Math.exp(this.centre - this.middle[k]);
      const error = Math.sqrt(this.S[k] / (this.n - 1));
      return { shape: k, share: this.shares[k], name: this.formulas.name(k), unit, error };
    }

    /* The 400 likeliest formulas; for the many others stands an even sample, in which each has the same share. */
    some() {
      const first = this.order.slice(0, ONE_BY_ONE).map((k) => [k, this.shares[k]]);
      const rest = this.order.slice(ONE_BY_ONE);
      const total = rest.reduce((sum, k) => sum + this.shares[k], 0);
      if (total < 1e-6) return first;
      for (let s = 0, at = 0, sum = this.shares[rest[0]]; s < SAMPLE; s++) {
        const wanted = ((s + 0.5) / SAMPLE) * total;
        while (sum < wanted && at < rest.length - 1) sum += this.shares[rest[++at]];
        first.push([rest[at], total / SAMPLE]);
      }
      return first;
    }

    /* Everything as t distributions of ln y at the new x: a list of { weight, places, widths }. */
    candidates(news) {
      const { formulas: F, n } = this;
      const parts = this.some().map(([k, weight]) => {
        const width = Math.sqrt((this.S[k] / (n - 1)) * (1 + 1 / n));
        const places = news.map((x) => {
          const value = F.value(F.shapes[k], x);
          return value > 0 === Boolean(this.positive[k]) ? Math.log(Math.abs(value)) - this.middle[k] : NaN;
        });
        return { weight, places, widths: news.map(() => width) };
      });
      this.rivalCurves.forEach((rival, r) => {
        if (this.rivals[r] <= LEAST) return;
        for (const part of rival.forecast(this.z, news)) parts.push({ ...part, weight: part.weight * this.rivals[r] });
      });
      return parts;
    }

    /* The next measured y at every new x: low, middle and high end of the 90% range, and the share of the candidates
       that have no value there (they are left out). */
    forecast(news) {
      const parts = this.candidates(news), table = studentTable(this.n - 1);
      const total = parts.reduce((sum, part) => sum + part.weight, 0);
      const strong = parts.filter((part) => part.weight > LEAST / 10);
      return news.map((x, i) => {
        const here = strong.filter((part) => Number.isFinite(part.places[i]));
        const weights = Float64Array.from(here, (part) => part.weight);
        const places = Float64Array.from(here, (part) => part.places[i]);
        const widths = Float64Array.from(here, (part) => part.widths[i]);
        const left = weights.reduce((a, b) => a + b, 0);
        const [low, middle, high] = [0.05, 0.5, 0.95].map((chance) =>
          Math.exp(Math.min(point(weights, places, widths, chance * left, table, this.n - 1) + this.centre, 700)));
        return { x, low, middle, high, without: Math.max(1 - left / total, 0) };
      });
    }
  }

  /* Where the mixture reaches this chance, by halving. */
  function point(weights, places, widths, wanted, table, free) {
    let low = Infinity, high = -Infinity, widest = 0;
    for (let k = 0; k < places.length; k++) {
      low = Math.min(low, places[k]);
      high = Math.max(high, places[k]);
      widest = Math.max(widest, widths[k]);
    }
    low -= 60 * widest;
    high += 60 * widest;
    for (let round = 0; round < 36; round++) {
      const middle = (low + high) / 2;
      let below = 0;
      for (let k = 0; k < places.length; k++) {
        const t = (middle - places[k]) / widths[k];
        const at = (t / Math.sqrt(t * t + free) + 1) * (TABLE / 2), whole = at | 0;
        below += weights[k] * (table[whole] + (at - whole) * (table[whole + 1] - table[whole]));
      }
      if (below < wanted) low = middle;
      else high = middle;
    }
    return (low + high) / 2;
  }

  const judge = (formulas, x, y) => new Verdict(formulas, x, y);

  const api = { Formulas, OneNumber, NAMES, LAW, NO_FORMULA, UNDECIDED, SURE, apply, eigen, judge, rivals, student, studentTable };
  if (typeof module === "object") module.exports = api;
  else globalThis.Laws = api;
})();
