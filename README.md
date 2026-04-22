# Cartographer

**Map projection science for game level design & spatial balance.**

Cartographer is a zero-dependency Python CLI that treats a game level as a cartographic surface. It reads a level grid annotated with per-cell difficulty values and applies classical map-projection mathematics to expose spatial-balance flaws before a single playtest.

## Overview

Game level editors provide exquisite geometric control, but they leave difficulty, risk, and player pacing as invisible properties. Cartographer answers distinct level-design questions using formal geodesy concepts translated directly into game-space:

- **Mercator distortion** models how distance from safe zones magnifies perceived threat.
- **Tissot's indicatrix** reveals directional danger bias via local challenge ellipses.
- **Topographic contours** trace difficulty isohypses to flag pacing cliffs and impassable ridges.
- **Azimuthal & equal-area audits** verify spawn-centric fairness and quadrant balance.
- **Delaunay triangulation** of enemy waypoints checks encounter coverage and navmesh sanity.

All algorithms are pure Python using only the standard library.

## Installation

```bash
cd cartographer
pip install -e .
```

Requires Python 3.9+.

## Usage

### Load a level grid

CSV columns: `x,y,tile_type,difficulty,spawn_flag`

```bash
cartographer load level.csv --grid 64x64
```

### Project difficulty

```bash
# Mercator-like exponential scaling from spawn
cartographer project level.csv --grid 64x64 --mode mercator --spawn 32,32 --output ascii

# Azimuthal re-projection
cartographer project level.csv --grid 64x64 --mode azimuthal --spawn 32,32 --output json

# Equal-area re-projection
cartographer project level.csv --grid 64x64 --mode equal-area --spawn 32,32 --output ascii
```

### Tissot challenge ellipses

```bash
cartographer tissot level.csv --grid 64x64 --spacing 8 --output ascii
```

### Difficulty contours

```bash
cartographer contour level.csv --grid 64x64 --step 0.5 --format json > pacing.json
```

### Fairness audits

```bash
cartographer audit level.csv --grid 64x64 --projection azimuthal
cartographer audit level.csv --grid 64x64 --projection equal-area
```

### Triangulate enemy waypoints

```bash
cartographer triangulate --waypoints enemies.csv --min-angle 15
```

## Architecture

```
cartographer/
├── __init__.py      # Package version
├── __main__.py      # python -m cartographer entry point
├── cli.py           # argparse CLI and dispatch
├── grid.py          # CSV grid loading
├── projections.py   # Mercator, azimuthal, equal-area, rasterization
├── tissot.py        # Tissot ellipse dataclass and sampling
├── contours.py      # Marching-squares isohypses
├── audit.py         # Azimuthal & equal-area fairness audits
├── triangulation.py # Bowyer–Watson Delaunay, circumcircles, angles
└── utils.py         # ASCII heatmaps, tables, SVG generation
```

- **CLI** (`cli.py`) is the only layer that touches `sys.argv` and `print()`.
- **Core modules** are stateless functions operating on plain Python lists.
- **No external dependencies** — `math`, `csv`, `json`, `argparse`, and `pathlib` only.

## Testing

```bash
pytest
```

The test suite includes:

- Mathematical invariants for each projection
- Contour accuracy on synthetic Gaussian peaks
- Tissot directionality checks
- Delaunay quality and graceful degradation
- CLI integration tests for every subcommand
- Performance baselines

## License

MIT
