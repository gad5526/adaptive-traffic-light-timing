# Adaptive Traffic Light Timing Prototype

A Python prototype that adapts traffic-light timing to **real, observed demand** at a busy four-way road junction — instead of splitting green time equally regardless of how unbalanced traffic actually is.

Built as my final-year project for the NCC Level 5 Diploma in Computing (ZCAS University, 2026).

---

## The problem

At peak hours, traffic at a junction is rarely balanced — one arterial may carry far more vehicles than the side roads. Traditional **fixed-time signals** split a cycle equally across all directions, so heavy approaches oversaturate while quiet ones sit nearly empty. Drivers experience this as wasted time and unfairness.

## The idea

Given the vehicle counts on each approach, redistribute a fixed **120-second cycle** so that green time follows actual demand.

## How the adaptive algorithm works

1. Observe the vehicle count over a 5-minute window for each direction.
2. Convert each count to cycle demand: `count × 0.4` (scaling a 5-minute count to one 120-second cycle).
3. Give each direction a proportional share of the cycle: `green_i = (demand_i / total_demand) × 120`.
4. Clamp every green time between **18 s** (minimum) and **60 s** (maximum).
5. Reassign any leftover seconds to the busiest direction still under the 60 s cap.

## Results

On a sample AM inbound-peak scenario (5-minute counts — N=165, S=45, E=40, W=45):

| Metric | Fixed timing | Adaptive timing |
|---|---|---|
| Average waiting time (s) | 86.69 | **58.12** |
| Vehicles still waiting per cycle | 41 | **19** |
| Vehicles served per cycle | 77 | **99** |

The adaptive approach served roughly **29% more vehicles per cycle** and cut **average waiting time by about a third**, by giving the dominant flow the green time it actually needed.

---

## Architecture

A simple, linear pipeline with a deliberate separation of concerns:

```
User input  →  Validation  →  TrafficCalculator  →  Results display
(counts)       (type/range)   fixed_timing()        (side-by-side)
                              adaptive_timing()
```

- **`main.py`** — owns the Tkinter user interface.
- **`traffic_logic.py`** — owns all calculation rules. It has no UI dependencies, so it can be imported and unit-tested in isolation.

This split is what made testing straightforward: the logic is verified without touching the interface.

## Modelling assumptions

Stated up front so fixed and adaptive runs stay comparable and results are reproducible:

- Saturation flow: 1650 pc/hr/lane (HCM-based, urban arterial)
- 2 approach lanes per direction
- 2 s start-up lost time per phase (subtracted from effective green)
- Uniform arrivals within the observation window
- Pedestrian phases reserved but not modelled in this version

## Testing

- **13 documented test cases**: valid input, invalid input (negative, non-numeric, missing), boundary values (zero and very high counts), fixed-timing logic, adaptive-timing logic, and sample AM/PM/off-peak scenarios — all passing.
- **5 automated unit tests** in `tests/test_traffic_logic.py`, run with **pytest** on every change.

---

## Running it

```bash
# Requires Python 3
python main.py        # launches the Tkinter interface

# Run the automated tests
pytest
```

Enter the vehicle counts for each direction, and the prototype displays the fixed and adaptive timings side by side for comparison.

## Project structure

```
.
├── main.py                      # Tkinter UI
├── traffic_logic.py             # calculation rules (fixed + adaptive)
└── tests/
    └── test_traffic_logic.py    # automated pytest suite
```

## Future work

- Replace the static 5-minute count with a live arrival stream.
- Model realistic bunching with Poisson-distributed arrivals.
- Feed the calculator directly from camera-based vehicle counts.

---

## Tech

**Python** · **Tkinter** · **pytest**

## Author

**Gad Nsenkey** — Backend & Full-Stack Developer, Lusaka, Zambia
[LinkedIn](https://www.linkedin.com/in/gad-nsenkey-657286412)
