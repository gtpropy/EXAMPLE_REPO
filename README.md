![LakeWatch](assets/logo.svg)

# LakeWatch

**A low-cost water-quality logger for Phewa Lake.**

> This is the **example submission** for ISTS CATALYST, made for students to study. It was written by an AI assistant, not by a competing team. See [AI usage](docs/ai_usage.md). Copying it into your own entry is not allowed.

## Problem
Phewa Lake matters to Pokhara for tourism, fishing and daily life. Rain, drains and litter can change its water quickly, and a single occasional sample misses those changes.

## Solution
A small ESP32 station measures pH, turbidity and temperature, sends them to a web server, and a dashboard shows each reading as **Safe**, **Caution** or **Unsafe** with the reason. It is a screening tool, **not a drinking-water test**.

![Dashboard](docs/screenshots/dashboard.png)

## Features
- Live badge with the reason for it, charts and a history table
- Readings stored in SQLite, with input validation and an optional API key
- Works without hardware using a sensor simulator

## Tech stack
ESP32 (Arduino C++), Python with Flask, SQLite, plain HTML and JavaScript, Chart.js (CDN), pytest.

## Architecture
```mermaid
flowchart LR
  S[Sensors] --> E[ESP32] -->|HTTP| A[Flask] --> D[(SQLite)]
  B[Dashboard] --> A
```
More in [docs/architecture.md](docs/architecture.md).

## Quick start
Needs Python 3.9 or newer.
```bash
git clone https://github.com/gtpropy/EXAMPLE_REPO && cd EXAMPLE_REPO
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python src/app.py
python3 tools/simulate_sensor.py   # run this one in a second terminal
```
Open http://127.0.0.1:8000. Charts need internet access for Chart.js. Run tests with `pytest`.

To receive data from a real ESP32, start the server with `LAKEWATCH_HOST=0.0.0.0` and set `LAKEWATCH_API_KEY`.

## Hardware
[Parts list and wiring](hardware/BOM.md), [schematic](hardware/schematic.svg), [firmware](hardware/firmware/lakewatch.ino). The hardware has **not** been built, and the firmware has **not** been compiled or tested.

## Team
Illustrative roles only; there are no real team members. A real entry lists names and what each person actually did.

| Name | Role | A member in this role would own |
|---|---|---|
| Member A | Hardware | Wiring, firmware, calibration |
| Member B | Backend | API, database, tests |
| Member C | Dashboard and docs | Web page, documentation, slides |

## Limitations and future work
- Thresholds are for screening only; bacteria and chemicals are not measured.
- Low-cost turbidity sensors are imprecise near 5 NTU.
- Sensors need calibration and cleaning; none has been done here.
- Next: field calibration, solar power, SMS alerts, several stations on a map.

## Documents
[documentation.pdf](documentation.pdf) | [presentation.pdf](presentation.pdf) | [AI usage](docs/ai_usage.md) | [sprint log](docs/sprint_log.md)

## Licence
[MIT](LICENSE)
