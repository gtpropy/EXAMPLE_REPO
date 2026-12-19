# Architecture

```mermaid
flowchart LR
  S[pH, turbidity, temperature sensors] --> E[ESP32 firmware]
  E -- HTTP POST JSON --> A[Flask app]
  M[simulate_sensor.py] -- HTTP POST JSON --> A
  A --> C[classify.py]
  A --> D[(SQLite)]
  B[Dashboard] -- GET /api/readings every 3 s --> A
```

1. A reading is validated against physical ranges. Bad input gets HTTP 400.
2. `classify.py` rates each value; the worst one decides Safe, Caution or Unsafe.
3. The reading, level and reasons are stored in SQLite.
4. The dashboard asks for the latest 50 readings and draws them.

## Screening limits

| Measure | Safe | Caution | Unsafe |
|---|---|---|---|
| pH | 6.5 to 8.5 | 6.0 to 9.0 | outside |
| Turbidity (NTU) | up to 5 | up to 25 | above 25 |
| Temperature (C) | up to 30 | above 30 | - |

The pH 6.5-8.5 and 5 NTU values follow common drinking-water guideline figures; the other limits were chosen for this example. None of this shows that water is safe to drink.
