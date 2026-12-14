"""GENESIS-1000 calculation core: physical constants, the calculation-sheet record, helpers.

Every subsystem module writes one or more Sheet objects. A sheet holds, in this order:
inputs (with source and range), governing equations, assumptions, results (with units),
engineering interpretation and uncertainty notes. run_all.py serialises the sheets to
data/design.json, site/data/design.js and docs/calcs/*.md, so the website, the drawings,
the 3D model and the report all read the same numbers.

All quantities are SI unless a unit string says otherwise.
"""
import math

# ---- physical constants (CODATA 2018 / IAU 2015) --------------------------------------
C = 299_792_458.0                 # speed of light, m/s
LY = 9.4607304725808e15           # light-year, m
AU = 1.495978707e11               # astronomical unit, m
PC = 3.0856775814913673e16        # parsec, m
DAY = 86_400.0                    # s
YEAR = 365.25 * DAY               # Julian year, s
G0 = 9.80665                      # standard gravity, m/s^2
SIGMA = 5.670374419e-8            # Stefan-Boltzmann, W/m^2/K^4
GRAV = 6.67430e-11                # gravitational constant
M_EARTH = 5.9722e24
R_EARTH = 6.371e6
M_SUN = 1.98847e30
R_SUN = 6.957e8
L_SUN = 3.828e26
S_EARTH = 1361.0                  # solar constant at 1 AU, W/m^2
MEV = 1.602176634e-13             # J
AMU = 1.66053906660e-27           # kg
MU0 = 4e-7 * math.pi


def rpm_to_rad(rpm):
    return rpm * 2.0 * math.pi / 60.0


def rad_to_rpm(w):
    return w * 60.0 / (2.0 * math.pi)


def chord(r, d):
    """Width of a horizontal chord at distance d from the centre of a circle of radius r."""
    return 2.0 * math.sqrt(max(r * r - d * d, 0.0))


def torus_shell_volume(Rc, ri, ro):
    """Pappus: volume of a torus shell of centre-line radius Rc between tube radii ri and ro."""
    return 2.0 * math.pi ** 2 * Rc * (ro * ro - ri * ri)


def torus_area(Rc, r):
    return 4.0 * math.pi ** 2 * Rc * r


def sig(x, n=3):
    """Round to n significant figures (for display tables only)."""
    if x == 0 or x is None or isinstance(x, str):
        return x
    return round(x, -int(math.floor(math.log10(abs(x)))) + (n - 1))


class Sheet:
    """One engineering calculation sheet."""

    def __init__(self, sid, title, system, purpose):
        self.id = sid
        self.title = title
        self.system = system
        self.purpose = purpose
        self.inputs = []
        self.equations = []
        self.assumptions = []
        self.results = []
        self.interpretation = []
        self.uncertainty = []
        self.tables = []
        self.refs = []
        self.vals = {}

    # kind: data (measured / published), requirement, design (a choice we made), assumption
    def inp(self, key, label, value, unit, kind="design", src="", lo=None, hi=None):
        self.inputs.append(dict(key=key, label=label, value=value, unit=unit, kind=kind,
                                src=src, lo=lo, hi=hi))
        self.vals[key] = value
        return value

    def eq(self, label, expr):
        self.equations.append(dict(label=label, expr=expr))

    def asm(self, text):
        self.assumptions.append(text)

    def res(self, key, label, value, unit, note=""):
        self.results.append(dict(key=key, label=label, value=value, unit=unit, note=note))
        self.vals[key] = value
        return value

    def note(self, text):
        self.interpretation.append(text)

    def unc(self, text):
        self.uncertainty.append(text)

    def table(self, name, columns, rows, caption=""):
        self.tables.append(dict(name=name, columns=columns, rows=rows, caption=caption))

    def ref(self, text):
        self.refs.append(text)

    def to_dict(self):
        return dict(id=self.id, title=self.title, system=self.system, purpose=self.purpose,
                    inputs=self.inputs, equations=self.equations, assumptions=self.assumptions,
                    results=self.results, interpretation=self.interpretation,
                    uncertainty=self.uncertainty, tables=self.tables, refs=self.refs)
