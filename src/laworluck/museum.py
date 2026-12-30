"""The museum: famous numbers, as they were known when somebody looked for their law.

All numbers were read at the source named beside them, none is from memory. `later` holds what was
measured afterwards. The order of the numbers is that of the source (for Moseley: of his papers),
so "the first four" is what the first four rows of the old table say.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Later:
    x: float
    y: float
    year: int
    who: str


@dataclass(frozen=True)
class Exhibit:
    key: str
    name: str
    year: int
    x_name: str
    y_name: str
    x: tuple
    y: tuple
    later: tuple
    law: str  # what is held to be right today
    note: str  # what history said
    source: str  # links
    log: bool  # both axes of the chart


_KEPLER = "https://en.wikipedia.org/wiki/Kepler%27s_laws_of_planetary_motion"
_PLANETS = "https://nssdc.gsfc.nasa.gov/planetary/factsheet/"
_CERES = "https://nssdc.gsfc.nasa.gov/planetary/factsheet/asteroidfact.html"
_GALILEO = "https://jse.amstat.org/datasets/galileo.txt"
_KLEIBER = "https://doi.org/10.3733/hilg.v06n11p315"
_PEOPLE = "https://en.wikipedia.org/wiki/Estimates_of_historical_world_population"

BOYLE = Exhibit(
    key="boyle",
    name="Air in a tube",
    year=1662,
    x_name="space for the air (quarter inches)",
    y_name="pressure (inches of mercury)",
    x=(48, 46, 44, 42, 40, 38, 36, 34, 32, 30, 28, 26, 24)
    + (23, 22, 21, 20, 19, 18, 17, 16, 15, 14, 13, 12),
    y=(29.125, 30.5625, 31.9375, 33.5, 35.3125, 37, 39.3125, 41.625, 44.1875)
    + (47.0625, 50.3125, 54.3125, 58.8125, 61.3125, 64.0625, 67.0625, 70.6875, 74.125)
    + (77.875, 82.75, 87.875, 93.0625, 100.4375, 107.8125, 117.5625),
    later=(),
    law="1 / x",
    note="Robert Boyle pressed air together with mercury. Half the space, twice the pressure: it "
    "is still taught as Boyle's law.",
    source="https://web.lemoyne.edu/GIUNTA/classicalcs/boyleform.html",
    log=False,
)

KEPLER = Exhibit(
    key="kepler",
    name="The years of the planets",
    year=1618,
    x_name="distance from the sun (that of the earth is 1)",
    y_name="time for one round (days)",
    x=(0.389, 0.724, 1, 1.524, 5.20, 9.510),
    y=(87.77, 224.70, 365.25, 686.95, 4332.62, 10759.2),
    later=(Later(19.1913, 30687.153, 1781, "Uranus"), Later(30.0690, 60190.03, 1846, "Neptune")),
    law="x ^ (3 / 2)",
    note="Johannes Kepler found the rule after years of trying. Two planets that he never knew "
    "obey it as well.",
    source=_KEPLER,
    log=True,
)

KEPLER_MODERN = Exhibit(
    key="kepler-modern",
    name="The same planets, measured today",
    year=2026,
    x_name=KEPLER.x_name,
    y_name=KEPLER.y_name,
    x=(0.38710, 0.72333, 1, 1.52366, 5.20336, 9.53707),
    y=(87.9693, 224.7008, 365.2564, 686.9796, 4332.8201, 10755.699),
    later=KEPLER.later,
    law="x ^ (3 / 2)",
    note="Kepler's six planets with the numbers of today. Uranus and Neptune are kept back, as if "
    "nobody had found them yet.",
    source=_KEPLER,
    log=True,
)

GALILEO_SHELF = Exhibit(
    key="galileo-shelf",
    name="A ball leaves the table level",
    year=1608,
    x_name="height of the start (punti)",
    y_name="distance of the landing (punti)",
    x=(1000, 828, 800, 600, 300),
    y=(1500, 1340, 1328, 1172, 800),
    later=(),
    law="x ^ (1 / 2)",
    note="Galileo Galilei let a ball roll down, leave the table level, and fall. The distance "
    "grows with the square root of the height.",
    source=_GALILEO,
    log=False,
)

GALILEO_FREE = Exhibit(
    key="galileo-free",
    name="A ball leaves the table downwards",
    year=1608,
    x_name="height of the start (punti)",
    y_name="distance of the landing (punti)",
    x=(1000, 800, 600, 450, 300, 200, 100),
    y=(573, 534, 495, 451, 395, 337, 253),
    later=(),
    law="",
    note="Without the level end the true formula holds the slope and the height of the table, two "
    "numbers that no short formula knows. Galileo published none for it.",
    source=_GALILEO,
    log=False,
)

COULOMB = Exhibit(
    key="coulomb",
    name="Two charged balls push each other",
    year=1785,
    x_name="distance of the balls (degrees)",
    y_name="force (twist of the wire in degrees)",
    x=(36, 18, 8.5),
    y=(36, 144, 575.5),
    later=(),
    law="1 / (x * x)",
    note="Charles-Augustin de Coulomb showed three measurements for the law of electric force. "
    "He was right, but these three alone do not decide it.",
    source="https://skullsinthestars.com/2026/03/19/coulombs-remarkable-experiment-in-electricity-1785/",
    log=False,
)

TITIUS = Exhibit(
    key="titius",
    name="The distances of the planets",
    year=1766,
    x_name="number of the planet (5 is left free)",
    y_name="distance from the sun (million km)",
    x=(1, 2, 3, 4, 6, 7),
    y=(57.9, 108.2, 149.6, 228.0, 778.5, 1432.0),
    later=(
        Later(8, 2867.0, 1781, "Uranus"),
        Later(5, 414.1, 1801, "Ceres"),
        Later(9, 4515.0, 1846, "Neptune"),
    ),
    law="",
    note="Johann Daniel Titius had a rule with doubled numbers. It was right about Uranus and "
    "Ceres and became famous. Then Neptune was found, far from where the rule wants it.",
    source=f"{_PLANETS} {_CERES}",
    log=False,
)

BALMER = Exhibit(
    key="balmer",
    name="The colours of hydrogen",
    year=1885,
    x_name="number of the line",
    y_name="wavelength (ten millionths of a millimetre)",
    x=(3, 4, 5, 6),
    y=(6562.10, 4860.74, 4340.1, 4101.2),
    later=tuple(
        Later(x, y, 1885, "Vogel") for x, y in zip(range(7, 12), (3969, 3887, 3834, 3795, 3769))
    ),
    law="x * x / (x * x - 4)",
    note="Johann Jakob Balmer, a schoolteacher, found a formula for four numbers. Then he heard of "
    "five more lines. They fit, and later the atom explained why.",
    source="https://web.lemoyne.edu/GIUNTA/balmer.html",
    log=False,
)

MOSELEY = Exhibit(
    key="moseley",
    name="X-rays of the elements",
    year=1913,
    x_name="number of the element",
    y_name="wavelength (hundred millionths of a centimetre)",
    x=(20, 22, 23, 24, 25, 26, 27, 28, 29, 30),
    y=(3.368, 2.758, 2.519, 2.301, 2.111, 1.946, 1.798, 1.662, 1.549, 1.445),
    later=tuple(
        Later(x, y, 1914, "Moseley")
        for x, y in (
            *((13, 8.364), (14, 7.142), (17, 4.750), (19, 3.759), (39, 0.838), (40, 0.794)),
            *((41, 0.750), (42, 0.721), (44, 0.638), (46, 0.584), (47, 0.560)),
        )
    ),
    law="1 / ((x - 1) * (x - 1))",
    note="Henry Moseley put the elements in their true order with this law. He took the 1 from "
    "Bohr's new theory of the atom. The numbers alone do not show it.",
    source="https://web.lemoyne.edu/GIUNTA/Moseley-article.html",
    log=True,
)

KLEIBER = Exhibit(
    key="kleiber",
    name="How much warmth an animal makes",
    year=1932,
    x_name="weight (kg)",
    y_name="warmth in a day (kcal)",
    x=(679, 342, 388, 64.1, 56.5, 45.6, 15.5, 11.6, 1.96, 0.300, 0.226, 0.173, 0.150),
    y=(8274, 6255, 6421, 1632, 1349, 1219.9, 525, 443, 106, 30.8, 25.5, 20.2, 19.5),
    later=(),
    law="",
    note="From steers to a dove. Max Kleiber chose the power 3/4 over 2/3, the power of the skin. "
    "People still argue about it.",
    source=_KLEIBER,
    log=True,
)

POPULATION = Exhibit(
    key="population",
    name="People on earth",
    year=1960,
    x_name="year",
    y_name="people (millions)",
    x=(1750, 1800, 1850, 1900, 1910, 1920, 1930, 1940, 1950, 1960),
    y=(791, 978, 1262, 1650, 1750, 1860, 2070, 2300, 2525, 3026),
    later=tuple(
        Later(x, y, x, "United Nations" if x < 2026 else "estimate")
        for x, y in (
            *((1970, 3691), (1980, 4449), (1990, 5321), (2000, 6128)),
            *((2010, 6916), (2015, 7349), (2026, 8300)),
        )
    ),
    law="",
    note="In 1960 three scientists fitted a curve like this and named the day on which it becomes "
    "infinite: 13 November 2026. Families became smaller, and the day passed.",
    source=f"{_PEOPLE} https://en.wikipedia.org/wiki/World_population "
    "https://doi.org/10.1126/science.132.3436.1291",
    log=False,
)

MUSEUM = (
    *(BOYLE, KEPLER, KEPLER_MODERN, GALILEO_SHELF, GALILEO_FREE, COULOMB),
    *(TITIUS, BALMER, MOSELEY, KLEIBER, POPULATION),
)
BY_KEY = {exhibit.key: exhibit for exhibit in MUSEUM}
