# Law or luck?

[![tests](../../actions/workflows/ci.yml/badge.svg)](../../actions/workflows/ci.yml)

In 1766 Johann Daniel Titius had a formula for the distances of the planets. It was right about Uranus,
which nobody had seen yet, and then it was far off for Neptune. In 1885 the schoolteacher Johann Jakob
Balmer found a formula for four colours of hydrogen. It is still right today.

Both formulas fitted the numbers of their time. Could one have known which was a law and which was luck?

Give this program a list of numbers, pairs of x and y. It tries every short formula there is, compares
them with curves that can be bent to fit, and says *law*, *no short formula* or *undecided*. Then it says
what should come next, and how sure that is.

![Left: the planets of 1766 with a wide forecast range that holds Uranus, Ceres and Neptune. Right: four colours of hydrogen from 1885 on a curve, and five later lines on the same curve](results/figures/story.png)

What I found:

1. **Balmer's four numbers are enough.** Of 223,063 different short formulas, his has over 99.9% of all
   the shares. Three of the four numbers would have done (99.9%). The five lines that he heard of later
   lie within 0.07% of the forecast.
2. **The planets of 1766 are not.** The best short formula has 7.7%. "Any growth", a curve with a free
   number, has 59.9%. The program would have said "undecided", with a wide range for the next planets. All
   three that were found later lie in it, Neptune too.
3. **Being exact counts more than having many numbers.** Kepler's six planets, with his own numbers, leave
   his law at 43.3%. With the numbers of today it has 97.7%.
4. **The program can be sure and wrong.** For the people on earth from 1750 to 1960 it prefers a hyperbola
   and expects 16,500 million for 2026. The true number is about 8,300 million. Numbers do not tell when a
   curve will end.
5. **When it is sure, it is right about as often as it says.** In 2,400 made-up cases the formulas with
   shares of 90% to 99% were right in 93.7% of the cases. The program had said 95.7% on average.
6. **Evolution finds a formula, and the next run finds another one.** 100 runs of the method from my
   course notebook on Kepler's numbers gave 96 different formulas.

![Animation of the web page: the planets of 1766 become known one by one, the range of the forecast changes, then the later planets appear in it; after that the same with the colours of hydrogen](web/demo.gif)

**Try it.** Download the project and open `web/index.html` in a browser. Choose famous numbers, move the
slider to forget some of them, and press "What came later". Or paste your own numbers. There is nothing to
install, and it loads nothing from the internet.

## How it works

**The formulas.** A short formula has at most five numbers and x's, like `x ^ (3 / 2)`, which has three. The
signs are `+ - * / ^` and the numbers 1, 2, 3 and 4. The factor in front, the unit, is free, because it
depends on whether somebody measures in days or in years. The program builds all 1,295,365 of them and
keeps each one once: 576,926 are different, and 223,063 differ in more than the unit.

**The rivals.** If the numbers follow x to the power 1.7031, some short formula always comes close. So
five kinds of curves with a free number are in the race as well: any power, any growth, any line, any
hyperbola, and any smooth curve. A rival is not judged by its best free number but by the average over
all of them. A curve that can be bent to fit anything pays for it.

**The shares.** Before it sees a number, the program gives one half of the chance to the formulas and one
half to the rivals. Then a candidate gains by its errors. With n numbers, half the error means a factor of
2<sup>n&minus;1</sup>: with 3 numbers that is 4, with 10 numbers it is 512. So a few numbers cannot decide much,
unless they are very exact. Nobody has to say how exact they are: that is unknown to the program and
averaged over, and so is the unit. All shares together are 100%.

**The verdict.** *Law* means that one formula has at least 90%. *No short formula* means that the rivals
together have at least 90%. Everything else is *undecided*. "Law" says that a formula stands out like a
law. It proves nothing.

**The forecast.** All candidates say what comes next, each counted by its share. The range holds the next
measured number with a chance of 90%, if the truth is among the candidates.

## Results

### The museum

Famous numbers, as they were known when somebody looked for their law.

![One bar for each of the 11 sets of numbers: hydrogen, the planets measured today and Boyle's air are nearly all one formula; most others belong to curves with a free number](results/figures/museum.png)

<!-- results:museum -->
| Numbers | How many | Verdict | Best formula | Its share | Strongest rival | Later ones in range |
| --- | --: | --- | --- | --: | --- | --: |
| Air in a tube, 1662 | 25 | law | `1 / x` | 91.1% | any hyperbola: 1.6% | - |
| The years of the planets, 1618 | 6 | undecided | `x ^ (3 / 2)` | 43.3% | any power: 56.5% | 2 of 2 |
| The same planets, measured today, 2026 | 6 | law | `x ^ (3 / 2)` | 97.7% | any power: 2.3% | 1 of 2 |
| A ball leaves the table level, 1608 | 5 | undecided | `x ^ (1 / 2)` | 24.1% | any power: 46.0% | - |
| A ball leaves the table downwards, 1608 | 7 | no short formula | `x ^ (1 / 3)` | 1.4% | any smooth curve: 93.2% | - |
| Two charged balls push each other, 1785 | 3 | undecided | `1 / (x * x)` | 3.4% | any power: 52.4% | - |
| The distances of the planets, 1766 | 6 | undecided | `(2 + (3 ^ (2 - x))) ^ x` | 7.7% | any growth: 59.9% | 3 of 3 |
| The colours of hydrogen, 1885 | 4 | law | `x / (x - (4 / x))` | over 99.9% | any power: under 0.1% | 0 of 5 |
| X-rays of the elements, 1913 | 10 | undecided | `x ^ ((1 / x) - 2)` | 10.9% | any power: 81.4% | 8 of 11 |
| How much warmth an animal makes, 1932 | 13 | undecided | `x ^ (3 / 4)` | 31.1% | any power: 63.9% | - |
| People on earth, 1960 | 10 | no short formula | `x ^ (3 * 4)` | under 0.1% | any hyperbola: 99.9% | 2 of 7 |

The unit in front of each formula is left out. Later ones: numbers measured afterwards, and how many of them lie in the 90% range of the forecast.
<!-- /results -->

The program is careful. It misses laws that are true: that of Kepler with his own numbers, that of
Coulomb, who showed only three measurements, and that of Moseley, whose formula has a number that he took
from a theory. The range for hydrogen is so narrow that the later lines, which were measured less
exactly, all lie just outside. This is a weakness: the program takes the later numbers to be as exact as
the first ones.

How the best formula's share grows with the numbers known:

<!-- results:history -->
| Numbers known | 3 | 4 | 5 | 6 | 12 | 18 | 25 |
| --- | --: | --: | --: | --: | --: | --: | --: |
| The colours of hydrogen, 1885 | 99.9% | over 99.9% |  |  |  |  |  |
| The years of the planets, 1618 | 16.3% | 33.8% | 65.3% | 43.3% |  |  |  |
| The same planets, measured today, 2026 | 99.9% | 99.6% | 93.8% | 97.7% |  |  |  |
| Air in a tube, 1662 | 32.0% | 35.7% | 25.6% | 46.9% | 56.4% | 87.0% | 91.1% |
| The distances of the planets, 1766 | 38.0% | 76.3% | 13.0% | 7.7% |  |  |  |

The share of the likeliest formula after the first 3, 4, 5, ... numbers. It need not be the same formula each time.
<!-- /results -->

### Are the shares honest?

I made the rules of the program while looking at this museum, so it cannot test them. This test uses
made-up numbers. The truth is drawn just as the program assumes it: a short formula in half of the cases, a rival in the other.

![Left: how often the best formula is right against the share that the program gives it; the four points lie near the diagonal. Right: about 90% of the later numbers lie in the 90% range](results/figures/honest.png)

<!-- results:honest -->
| Share of the best formula | Cases | Said on average | Right | Right, cases |
| --- | --: | --: | --: | --: |
| under 50% | 1,508 | 7.0% | 8.2% | 123 |
| 50% to 90% | 365 | 72.8% | 69.9% | 255 |
| 90% to 99% | 223 | 95.7% | 93.7% | 209 |
| 99% or more | 304 | 99.8% | 99.3% | 302 |

Right: the best formula is the one that made the numbers. Of the later numbers, these lie in the 90% range: 90.9% inside the known range, 89.4% at 1.5 times the largest x, 89.8% at 3 times the largest x.
<!-- /results -->

This tests the arithmetic, not the world. The world need not draw its laws like this.

### Truths that are no short formula

Here nothing short is true. The first four truths are rivals of the race, the other five are in no list of
the program at all.

<!-- results:no_law -->
| Truth | Cases | No short formula | Undecided | Law | inside the known range | at 1.5 times the largest x | at 3 times the largest x |
| --- | --: | --: | --: | --: | --: | --: | --: |
| any power | 540 | 365 | 162 | 13 | 89% | 92% | 91% |
| any line | 540 | 134 | 387 | 19 | 90% | 92% | 90% |
| any growth | 540 | 380 | 159 | 1 | 92% | 90% | 90% |
| any hyperbola | 540 | 366 | 173 | 1 | 89% | 91% | 92% |
| wave on a line | 540 | 249 | 290 | 1 | 91% | 90% | 77% |
| S-shape | 540 | 372 | 168 | 0 | 90% | 78% | 90% |
| bell | 540 | 418 | 120 | 2 | 89% | 68% | 34% |
| two decays | 540 | 256 | 283 | 1 | 90% | 65% | 45% |
| random walk | 540 | 109 | 431 | 0 | 93% | 82% | 75% |

Called a law, all of them wrongly: 38 of 4,860. The last three columns: how many of the later numbers lie in the 90% range.
<!-- /results -->

It called 38 of 4,860 a law. 32 of these are lines and powers whose free number happened to be close to a
simple one. What fails here is the forecast: when a bell bends down after the last known number, only
34% of the far numbers lie in the range.

### What it needs to find a law

![Lines for errors from 0.01% to 3%: with errors of 0.01% four numbers find 86% of the laws, with errors of 3% twenty numbers find half of them](results/figures/need.png)

<!-- results:need -->
| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 81% | 86% | 88% | 93% | 94% | 92% | 96% |
| 0.1% | 45% | 66% | 84% | 84% | 85% | 89% | 90% |
| 0.3% | 33% | 54% | 60% | 66% | 71% | 78% | 84% |
| 1% | 8% | 30% | 39% | 55% | 60% | 67% | 72% |
| 3% | 3% | 12% | 13% | 24% | 31% | 42% | 50% |

How often a true short formula is found and called a law (160 random ones for each number in the table, of length 2 to 5). Of 3,430 laws that were called, 35 were the wrong formula.
<!-- /results -->

### Evolution against trying everything

My notebook looks for a formula by evolution: formulas are paired, swap parts, and the better ones
survive. On its own task, x<sup>3</sup> + x<sup>2</sup> + x, it finds the answer in about half of the runs.

<!-- results:evolution -->
| Method | Finds the formula | Seconds | Formulas looked at |
| --- | --: | --: | --: |
| Evolution, as in my notebook | 53 of 100 runs | 0.10 | 1,440 |
| Trying every formula | always | 0.23 | 102,934 |

The years of the planets, 1618: 100 runs of the evolution give 96 different formulas, with errors from 0.5% to 12.0%.

The distances of the planets, 1766: 100 runs of the evolution give 100 different formulas, with errors from 2.8% to 26.0%.
<!-- /results -->

Evolution is faster, and it can build longer formulas. But a single run shows one winner and does not say how
many others would have done as well.

### Other choices

The signs, the numbers 1 to 4, the length and the half for the formulas are my choices. This is what others
would change:

<!-- results:signs -->
| Change | Same verdict | What changes |
| --- | --: | --- |
| without ^ | 6 of 11 | kepler: no short formula; kepler-modern: no short formula; galileo-shelf: no short formula; titius: no short formula; kleiber: no short formula |
| numbers 1 to 3 | 10 of 11 | kleiber: no short formula |
| length up to 4 | 11 of 11 | - |
| length up to 4, numbers 1 to 9 | 9 of 11 | boyle: undecided; moseley: no short formula |
| 20% for the formulas | 8 of 11 | boyle: undecided; coulomb: no short formula; moseley: no short formula |
| 80% for the formulas | 10 of 11 | galileo-free: undecided |
| without any power | 10 of 11 | kepler: law |
| without any growth | 11 of 11 | - |
| without any line | 11 of 11 | - |
| without any hyperbola | 11 of 11 | - |
| without any smooth curve | 10 of 11 | galileo-free: undecided |

The names are those of the command `law-or-luck museum`.
<!-- /results -->

Balmer's formula, the modern planets and the people on earth keep their verdicts under all of these
changes but one: without the sign `^` the law of the planets cannot be written. The museum's undecided
cases depend more on such choices.

### Time

<!-- results:speed -->
| Length up to | Tried | Different | Shapes | Seconds: the list | New x | New y |
| --- | --: | --: | --: | --: | --: | --: |
| 1 | 5 | 5 | 2 | 0.001 | 0.000 | 0.009 |
| 2 | 125 | 55 | 18 | 0.007 | 0.001 | 0.008 |
| 3 | 2,125 | 1,005 | 329 | 0.013 | 0.001 | 0.009 |
| 4 | 50,325 | 22,631 | 8,182 | 0.100 | 0.003 | 0.009 |
| 5 | 1,295,365 | 576,926 | 223,063 | 2.967 | 0.064 | 0.026 |

Median of three runs, with the six numbers of Kepler.
<!-- /results -->

## Use it on your own numbers

Python 3.11 or newer.

```bash
pip install -e .
law-or-luck numbers.csv --at 12,40     # x in the first column, y in the second; what comes at 12 and at 40?
law-or-luck museum                     # the list of famous numbers
law-or-luck museum titius --show 3     # one of them, with the three best formulas
```

It takes 3 to 100 numbers (from a longer file it takes an even sample). All x must be greater than 0, and all y must have the same sign. The last command prints:

```text
The distances of the planets, 1766
x: number of the planet (5 is left free); y: distance from the sun (million km)

6 numbers. 1,295,365 formulas tried, 223,063 different shapes.

UNDECIDED: several candidates explain the numbers about as well.

     Share  Typical error  Candidate
      7.7%           2.9%  y = 11.60 * ((2 + (3 ^ (2 - x))) ^ x)
      5.5%          11.6%  y = 11.49 * (4 + (2 ^ x))
      3.9%          12.4%  y = 30.32 * (3 ^ (x / 2))
     19.7%                 all other formulas together
     59.9%                 any growth
      2.4%                 any smooth curve

What came later: 3 of 3 inside the 90% range.
  1781, Uranus: x = 8, y = 2,867. Forecast 2,405 (1,553 to 3,641): inside, 19.2% off
  1801, Ceres: x = 5, y = 414.1. Forecast 442.2 (334.4 to 607.9): inside, 6.4% off
  1846, Neptune: x = 9, y = 4,515. Forecast 4,127 (2,485 to 7,226): inside, 9.4% off

Johann Daniel Titius had a rule with doubled numbers. It was right about Uranus and Ceres and became famous. Then Neptune was found, far from where the rule wants it.
Source: https://nssdc.gsfc.nasa.gov/planetary/factsheet/ https://nssdc.gsfc.nasa.gov/planetary/factsheet/asteroidfact.html
```

To make all results again (about 7 minutes on a laptop):

```bash
pip install -e ".[experiments]"
python experiments/run.py
python experiments/report.py      # the tables on this page
python experiments/figures.py
```

## What changed from my notebook

[My notebook](notebooks/original_notebook.ipynb) builds genetic programming from scratch. It finds the
formula behind 50 exact points and stops there. This project asks what the notebook could not say: how many
other formulas fit as well, and what follows from that. The evolution is still here
([`evolution.py`](src/laworluck/evolution.py)); with seed 42 it gives the notebook's own formula.

## Files

| File | What it does |
|---|---|
| `src/laworluck/formulas.py` | the list of all short formulas, each one once |
| `src/laworluck/rivals.py` | the five kinds of curves with a free number |
| `src/laworluck/race.py` | the shares, the verdict and the forecast |
| `src/laworluck/museum.py` | the famous numbers, with their sources |
| `src/laworluck/evolution.py` | the evolution from my notebook |
| `src/laworluck/read.py`, `src/laworluck/report.py`, `src/laworluck/cli.py` | reading files, the text of the command, and the command |
| `experiments/` | one file for each experiment, `run.py`, `report.py` (tables) and `figures.py` |
| `results/` | the numbers behind this page; [`summary.md`](results/summary.md) has longer tables and all sources |
| `web/` | the page: `laws.js` is the whole method in JavaScript, `museum.js` the famous numbers, `page.js` draws, `words.js` holds the sentences |
| `tests/` | the tests |

To run the tests: `pip install -e ".[dev]"`, then `python -m pytest`. They count the short formulas a second
time with exact fractions, compare the shares with integrals worked out in another way, and check the page's
JavaScript against the Python program and every number on this page against the files in `results/`.

## What I learned

- **A good fit is the beginning of the question.** For six numbers there is nearly always a short formula
  that comes close. Only the count of the others tells what that is worth.
- **Test the test.** In the first version of the honesty test, the program seemed too sure of itself in the
  middle class. The fault was in the test: it drew nearly flat curves too often, more often than the program
  assumes. Drawn right, the difference is within luck.
- **Two versions find each other's mistakes.** The page's list had 13 formulas fewer than the Python list.
  Neither was wrong in a way that showed: the places at which formulas are compared were round numbers, some
  values fell exactly on a border of the rounding, and a few formulas were counted twice.
- **A narrow range is a strong claim.** Balmer's formula is right, and still all five later lines miss the
  range, because they were measured less exactly than the first four.

## Limitations

- Not in the race: formulas with two free numbers, sines, and everything longer than five. If one of them
  is the truth, a smooth curve or a short formula nearby takes its place.
- The signs and numbers were chosen by somebody who knew these laws. The 4 makes Balmer's formula short.
- Half of the chance for the formulas is a choice, and so are the five kinds of rivals. See
  [Other choices](#other-choices).
- All numbers are taken to have the same relative error.
- Five pairs among the 8,182 shapes up to length 4 are the same for every real x and stand in the list twice,
  such as `((3 - x) ^ x) ^ 3` and `((3 - x) ^ 3) ^ x`. Longer formulas hold more such pairs.
- The question and the method are not new. Efron asked it about the rule of Titius in 1971. Others have tried
  all formulas (Kammerer et al. 2020, Bartlett et al. 2023) and weighed formulas by their chance (Guimerà et
  al. 2020). What I added: rivals with a free number in the same race, a verdict, history as the
  test, and a page that does it live.

## References

- Bartlett, D. J., Desmond, H., Ferreira, P. G. (2023). Exhaustive symbolic regression. *IEEE Transactions
  on Evolutionary Computation*. [doi:10.1109/TEVC.2023.3280250](https://doi.org/10.1109/TEVC.2023.3280250)
- Efron, B. (1971). Does an observed sequence of numbers follow a simple rule? (Another look at Bode's
  law). *Journal of the American Statistical Association* 66.
  [doi:10.1080/01621459.1971.10482299](https://doi.org/10.1080/01621459.1971.10482299)
- Foerster, H. von, Mora, P. M., Amiot, L. W. (1960). Doomsday: Friday, 13 November, A.D. 2026. *Science* 132.
  [doi:10.1126/science.132.3436.1291](https://doi.org/10.1126/science.132.3436.1291)
- Guimerà, R. et al. (2020). A Bayesian machine scientist to aid in the solution of challenging scientific
  problems. *Science Advances* 6. [doi:10.1126/sciadv.aav6971](https://doi.org/10.1126/sciadv.aav6971)
- Kammerer, L. et al. (2020). Symbolic regression by exhaustive search. *Genetic Programming Theory and
  Practice XVII*. [doi:10.1007/978-3-030-39958-0_5](https://doi.org/10.1007/978-3-030-39958-0_5)
- Kass, R. E., Raftery, A. E. (1995). Bayes factors. *Journal of the American Statistical Association* 90.
  [doi:10.1080/01621459.1995.10476572](https://doi.org/10.1080/01621459.1995.10476572) (how the shares are
  worked out)
- Koza, J. R. (1994). Genetic programming as a means for programming computers by natural selection.
  *Statistics and Computing* 4. [doi:10.1007/BF00175355](https://doi.org/10.1007/BF00175355)
- O'Hagan, A. (1978). Curve fitting and optimal design for prediction. *Journal of the Royal Statistical
  Society B* 40. [doi:10.1111/j.2517-6161.1978.tb01643.x](https://doi.org/10.1111/j.2517-6161.1978.tb01643.x)
  (the smooth curves)
- Uy, N. Q. et al. (2011). Semantically-based crossover in genetic programming: application to real-valued
  symbolic regression. *Genetic Programming and Evolvable Machines* 12.
  [doi:10.1007/s10710-010-9121-2](https://doi.org/10.1007/s10710-010-9121-2) (the task of the notebook)
- The famous numbers: every source is linked in [`summary.md`](results/summary.md).

## License

[MIT](LICENSE).
