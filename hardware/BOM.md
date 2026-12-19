# Bill of materials

Prices are rough estimates in NPR, not quotations. Check with a local shop.

| Part | Qty | Approx. NPR |
|---|---|---|
| ESP32 dev board | 1 | 900 |
| Analog pH sensor kit | 1 | 3500 |
| Turbidity sensor (DFRobot SEN0189 or similar) | 1 | 1500 |
| Waterproof DS18B20 probe | 1 | 350 |
| Resistors (2 x 10k, 2 x 20k, 1 x 4.7k) | 5 | 50 |
| Breadboard and jumper wires | 1 | 400 |
| Waterproof box and USB power bank | 1 | 2000 |
| **Total** | | **about 8700** |

## Wiring

| Sensor pin | Connects to |
|---|---|
| pH module VCC / GND | VIN (5V) / GND |
| pH module PO | 10k to GPIO34, 20k from GPIO34 to GND |
| Turbidity VCC / GND | VIN (5V) / GND |
| Turbidity output | 10k to GPIO35, 20k from GPIO35 to GND |
| DS18B20 red / black | 3V3 / GND |
| DS18B20 data | GPIO4, with 4.7k to 3V3 |

The dividers keep the 5V sensor outputs at a safe level for the ESP32.

![Schematic](schematic.svg)
