# Results

Written by `python experiments/report.py` from the CSV files here.

## The museum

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

## The museum, number by number

| Numbers known | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| Air in a tube, 1662 | 32.0% | 35.7% | 25.6% | 46.9% | 21.8% | 33.5% | 40.5% | 17.6% | 52.5% | 56.4% | 63.0% | 72.3% | 79.9% | 85.5% | 82.3% | 87.0% | 91.4% | 92.0% | 92.2% | 85.7% | 89.1% | 84.1% | 91.1% |
| The years of the planets, 1618 | 16.3% | 33.8% | 65.3% | 43.3% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| The same planets, measured today, 2026 | 99.9% | 99.6% | 93.8% | 97.7% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A ball leaves the table level, 1608 | 7.1% | 2.7% | 24.1% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| A ball leaves the table downwards, 1608 | under 0.1% | 3.5% | 4.2% | 28.2% | 1.4% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Two charged balls push each other, 1785 | 3.4% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| The distances of the planets, 1766 | 38.0% | 76.3% | 13.0% | 7.7% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| The colours of hydrogen, 1885 | 99.9% | over 99.9% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| X-rays of the elements, 1913 | 2.6% | 4.8% | 4.7% | 6.1% | 6.9% | 2.3% | 3.7% | 10.9% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| How much warmth an animal makes, 1932 | 3.7% | 14.0% | 8.0% | 11.8% | 25.8% | 34.3% | 39.3% | 56.3% | 51.3% | 47.5% | 31.1% |  |  |  |  |  |  |  |  |  |  |  |  |
| People on earth, 1960 | 2.7% | 6.0% | 5.4% | 1.0% | 0.7% | under 0.1% | under 0.1% | under 0.1% |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

The share of the likeliest formula after the first 3, 4, 5, ... numbers. It need not be the same formula each time.

## Are the shares honest?

| Share of the best formula | Cases | Said on average | Right | Right, cases |
| --- | --: | --: | --: | --: |
| under 50% | 1,508 | 7.0% | 8.2% | 123 |
| 50% to 90% | 365 | 72.8% | 69.9% | 255 |
| 90% to 99% | 223 | 95.7% | 93.7% | 209 |
| 99% or more | 304 | 99.8% | 99.3% | 302 |

Right: the best formula is the one that made the numbers. Of the later numbers, these lie in the 90% range: 90.9% inside the known range, 89.4% at 1.5 times the largest x, 89.8% at 3 times the largest x.

| Cases with | inside the known range | at 1.5 times the largest x | at 3 times the largest x |
| --- | --: | --: | --: |
| 4 numbers | 90.8% | 89.9% | 89.8% |
| 6 numbers | 90.5% | 87.3% | 88.4% |
| 10 numbers | 91.0% | 90.4% | 90.6% |
| 20 numbers | 91.3% | 89.9% | 90.5% |
| errors of 0.1% | 90.8% | 88.1% | 87.7% |
| errors of 1% | 91.0% | 88.9% | 90.9% |
| errors of 5% | 91.0% | 91.1% | 90.8% |

## Truths that are no short formula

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

The wrong laws:

| Truth | Numbers | Errors | Called | Share |
| --- | --: | --: | --- | --: |
| bell | 6 | 1% | `x` | 95.4% |
| any power | 6 | 5% | `x` | 93.1% |
| any power | 6 | 5% | `x` | 96.7% |
| any hyperbola | 6 | 0.1% | `1 / (1 + x)` | 92.6% |
| any power | 6 | 5% | `x * x` | 90.7% |
| any power | 6 | 1% | `x * x` | 91.2% |
| two decays | 6 | 0.1% | `1 + (2 ^ (3 - x))` | 91.0% |
| bell | 6 | 1% | `x` | 90.6% |
| any line | 6 | 0.1% | `2 + (3 * x)` | 91.1% |
| any line | 6 | 0.1% | `1 + x` | 99.4% |
| any line | 6 | 0.1% | `3 + (x + x)` | 94.0% |
| any line | 6 | 1% | `2 + x` | 92.1% |
| any line | 6 | 0.1% | `1 + (x + x)` | 95.5% |
| any power | 6 | 1% | `x` | 97.2% |
| any growth | 6 | 5% | `x` | 92.9% |
| any line | 6 | 0.1% | `1 + (x + x)` | 93.4% |
| any line | 6 | 1% | `2 + x` | 96.0% |
| any line | 6 | 0.1% | `2 + x` | 96.0% |
| any line | 12 | 0.1% | `2 + (3 * x)` | 93.4% |
| any power | 12 | 0.1% | `x * x` | 98.4% |
| any power | 12 | 1% | `x ^ 3` | 95.6% |
| any line | 12 | 0.1% | `2 + x` | 99.4% |
| any line | 12 | 1% | `1 + x` | 97.7% |
| any line | 12 | 1% | `1 + x` | 97.0% |
| any power | 12 | 0.1% | `x` | 98.0% |
| any power | 12 | 5% | `x` | 95.1% |
| wave on a line | 12 | 1% | `x / (4 + x)` | 97.0% |
| any power | 12 | 5% | `x` | 94.9% |
| any line | 12 | 1% | `3 + x` | 93.0% |
| any line | 12 | 0.1% | `2 + (3 * x)` | 95.3% |
| any power | 20 | 5% | `x` | 96.4% |
| any line | 20 | 0.1% | `2 + x` | 98.5% |
| any line | 20 | 5% | `x` | 96.2% |
| any power | 20 | 5% | `x` | 97.0% |
| any line | 20 | 0.1% | `3 + (x / 4)` | 94.3% |
| any power | 20 | 5% | `x` | 95.0% |
| any line | 20 | 5% | `3 + x` | 91.3% |
| any line | 20 | 1% | `1 + x` | 97.8% |

## What it needs to find a law

| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 81% | 86% | 88% | 93% | 94% | 92% | 96% |
| 0.1% | 45% | 66% | 84% | 84% | 85% | 89% | 90% |
| 0.3% | 33% | 54% | 60% | 66% | 71% | 78% | 84% |
| 1% | 8% | 30% | 39% | 55% | 60% | 67% | 72% |
| 3% | 3% | 12% | 13% | 24% | 31% | 42% | 50% |

How often a true short formula is found and called a law (160 random ones for each number in the table, of length 2 to 5). Of 3,430 laws that were called, 35 were the wrong formula.

Length 2:

| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 98% | 98% | 100% | 100% | 100% | 100% | 100% |
| 0.1% | 85% | 95% | 100% | 98% | 100% | 100% | 98% |
| 0.3% | 65% | 82% | 78% | 90% | 92% | 100% | 92% |
| 1% | 15% | 50% | 52% | 70% | 88% | 95% | 92% |
| 3% | 5% | 22% | 22% | 20% | 22% | 45% | 60% |

Length 3:

| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 92% | 92% | 92% | 100% | 98% | 98% | 98% |
| 0.1% | 52% | 68% | 88% | 82% | 85% | 95% | 92% |
| 0.3% | 38% | 60% | 62% | 55% | 72% | 78% | 82% |
| 1% | 10% | 32% | 38% | 57% | 68% | 65% | 72% |
| 3% | 8% | 15% | 18% | 22% | 50% | 55% | 55% |

Length 4:

| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 82% | 85% | 80% | 92% | 85% | 85% | 90% |
| 0.1% | 30% | 50% | 78% | 72% | 78% | 80% | 90% |
| 0.3% | 20% | 48% | 50% | 65% | 65% | 68% | 80% |
| 1% | 2% | 25% | 40% | 48% | 42% | 52% | 72% |
| 3% | 0% | 8% | 8% | 30% | 32% | 48% | 42% |

Length 5:

| Errors | 3 numbers | 4 numbers | 5 numbers | 6 numbers | 8 numbers | 12 numbers | 20 numbers |
| --- | --: | --: | --: | --: | --: | --: | --: |
| 0.01% | 52% | 70% | 78% | 80% | 92% | 85% | 95% |
| 0.1% | 12% | 50% | 70% | 85% | 78% | 80% | 80% |
| 0.3% | 10% | 28% | 50% | 52% | 52% | 65% | 80% |
| 1% | 2% | 12% | 25% | 45% | 42% | 55% | 52% |
| 3% | 0% | 2% | 5% | 22% | 18% | 20% | 42% |

## Evolution against trying everything

| Method | Finds the formula | Seconds | Formulas looked at |
| --- | --: | --: | --: |
| Evolution, as in my notebook | 53 of 100 runs | 0.10 | 1,440 |
| Trying every formula | always | 0.23 | 102,934 |

The years of the planets, 1618: 100 runs of the evolution give 96 different formulas, with errors from 0.5% to 12.0%.

The distances of the planets, 1766: 100 runs of the evolution give 100 different formulas, with errors from 2.8% to 26.0%.

## Other choices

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

## Time

| Length up to | Tried | Different | Shapes | Seconds: the list | New x | New y |
| --- | --: | --: | --: | --: | --: | --: |
| 1 | 5 | 5 | 2 | 0.001 | 0.000 | 0.009 |
| 2 | 125 | 55 | 18 | 0.007 | 0.001 | 0.008 |
| 3 | 2,125 | 1,005 | 329 | 0.013 | 0.001 | 0.009 |
| 4 | 50,325 | 22,631 | 8,182 | 0.100 | 0.003 | 0.009 |
| 5 | 1,295,365 | 576,926 | 223,063 | 2.967 | 0.064 | 0.026 |

Median of three runs, with the six numbers of Kepler.

## The later numbers

| Numbers | x | When, who | Low | Middle | High | Measured | Inside | Away from the middle |
| --- | --: | --- | --: | --: | --: | --: | --: | --: |
| The years of the planets | 19.1913 | 1781, Uranus | 30,450 | 30,820 | 31,130 | 30,690 | yes | 0.4% |
| The years of the planets | 30.069 | 1846, Neptune | 59,720 | 60,500 | 61,170 | 60,190 | yes | 0.5% |
| The same planets, measured today | 19.1913 | 1781, Uranus | 30,690 | 30,700 | 30,720 | 30,690 | no | 0.1% |
| The same planets, measured today | 30.069 | 1846, Neptune | 60,180 | 60,220 | 60,250 | 60,190 | yes | under 0.1% |
| The distances of the planets | 8 | 1781, Uranus | 1,553 | 2,405 | 3,641 | 2,867 | yes | 19.2% |
| The distances of the planets | 5 | 1801, Ceres | 334.4 | 442.2 | 607.9 | 414.1 | yes | 6.4% |
| The distances of the planets | 9 | 1846, Neptune | 2,485 | 4,127 | 7,226 | 4,515 | yes | 9.4% |
| The colours of hydrogen | 7 | 1885, Vogel | 3,969 | 3,970 | 3,970 | 3,969 | no | under 0.1% |
| The colours of hydrogen | 8 | 1885, Vogel | 3,888 | 3,889 | 3,889 | 3,887 | no | under 0.1% |
| The colours of hydrogen | 9 | 1885, Vogel | 3,835 | 3,835 | 3,835 | 3,834 | no | under 0.1% |
| The colours of hydrogen | 10 | 1885, Vogel | 3,797 | 3,797 | 3,798 | 3,795 | no | 0.1% |
| The colours of hydrogen | 11 | 1885, Vogel | 3,770 | 3,770 | 3,770 | 3,769 | no | under 0.1% |
| X-rays of the elements | 13 | 1914, Moseley | 8.255 | 8.299 | 8.464 | 8.364 | yes | 0.8% |
| X-rays of the elements | 14 | 1914, Moseley | 7.072 | 7.107 | 7.208 | 7.142 | yes | 0.5% |
| X-rays of the elements | 17 | 1914, Moseley | 4.716 | 4.734 | 4.757 | 4.750 | yes | 0.3% |
| X-rays of the elements | 19 | 1914, Moseley | 3.739 | 3.751 | 3.763 | 3.759 | yes | 0.2% |
| X-rays of the elements | 39 | 1914, Moseley | 0.8304 | 0.8338 | 0.8405 | 0.8380 | yes | 0.5% |
| X-rays of the elements | 40 | 1914, Moseley | 0.7875 | 0.7908 | 0.7979 | 0.7940 | yes | 0.4% |
| X-rays of the elements | 41 | 1914, Moseley | 0.7477 | 0.7510 | 0.7584 | 0.7500 | yes | 0.1% |
| X-rays of the elements | 42 | 1914, Moseley | 0.7109 | 0.7141 | 0.7218 | 0.7210 | yes | 1.0% |
| X-rays of the elements | 44 | 1914, Moseley | 0.6449 | 0.6479 | 0.6561 | 0.6380 | no | 1.5% |
| X-rays of the elements | 46 | 1914, Moseley | 0.5875 | 0.5904 | 0.5990 | 0.5840 | no | 1.1% |
| X-rays of the elements | 47 | 1914, Moseley | 0.5616 | 0.5645 | 0.5733 | 0.5600 | no | 0.8% |
| People on earth | 1970 | 1970, United Nations | 3,099 | 3,303 | 3,522 | 3,691 | no | 11.8% |
| People on earth | 1980 | 1980, United Nations | 3,586 | 3,853 | 4,146 | 4,449 | no | 15.5% |
| People on earth | 1990 | 1990, United Nations | 4,246 | 4,624 | 5,052 | 5,321 | no | 15.1% |
| People on earth | 2000 | 2000, United Nations | 5,192 | 5,780 | 6,483 | 6,128 | yes | 6.0% |
| People on earth | 2010 | 2010, United Nations | 6,660 | 7,706 | 9,082 | 6,916 | yes | 10.2% |
| People on earth | 2015 | 2015, United Nations | 7,748 | 9,245 | 11,380 | 7,349 | no | 20.5% |
| People on earth | 2026 | 2026, estimate | 12,050 | 16,500 | 25,820 | 8,300 | no | 49.7% |

## Where the numbers come from

| Numbers | x | y | Known | Later | Source |
| --- | --- | --- | --: | --: | --- |
| Air in a tube, 1662 | space for the air (quarter inches) | pressure (inches of mercury) | 25 | 0 | [1](https://web.lemoyne.edu/GIUNTA/classicalcs/boyleform.html) |
| The years of the planets, 1618 | distance from the sun (that of the earth is 1) | time for one round (days) | 6 | 2 | [1](https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion) |
| The same planets, measured today, 2026 | distance from the sun (that of the earth is 1) | time for one round (days) | 6 | 2 | [1](https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion) |
| A ball leaves the table level, 1608 | height of the start (punti) | distance of the landing (punti) | 5 | 0 | [1](https://jse.amstat.org/datasets/galileo.txt) |
| A ball leaves the table downwards, 1608 | height of the start (punti) | distance of the landing (punti) | 7 | 0 | [1](https://jse.amstat.org/datasets/galileo.txt) |
| Two charged balls push each other, 1785 | distance of the balls (degrees) | force (twist of the wire in degrees) | 3 | 0 | [1](https://skullsinthestars.com/2026/03/19/coulombs-remarkable-experiment-in-electricity-1785/) |
| The distances of the planets, 1766 | number of the planet (5 is left free) | distance from the sun (million km) | 6 | 3 | [1](https://nssdc.gsfc.nasa.gov/planetary/factsheet/) [2](https://nssdc.gsfc.nasa.gov/planetary/factsheet/asteroidfact.html) |
| The colours of hydrogen, 1885 | number of the line | wavelength (ten millionths of a millimetre) | 4 | 5 | [1](https://web.lemoyne.edu/GIUNTA/balmer.html) |
| X-rays of the elements, 1913 | number of the element | wavelength (hundred millionths of a centimetre) | 10 | 11 | [1](https://web.lemoyne.edu/GIUNTA/Moseley-article.html) |
| How much warmth an animal makes, 1932 | weight (kg) | warmth in a day (kcal) | 13 | 0 | [1](https://doi.org/10.3733/hilg.v06n11p315) |
| People on earth, 1960 | year | people (millions) | 10 | 7 | [1](https://en.wikipedia.org/wiki/Estimates_of_historical_world_population) [2](https://en.wikipedia.org/wiki/World_population) [3](https://doi.org/10.1126/science.132.3436.1291) |
