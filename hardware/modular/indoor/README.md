# Modular indoor monitor

Part of the [modular monitors](../README.md): this is the indoor version. The outdoor version is in [`../outdoor/`](../outdoor/README.md).

A wall-hung indoor air-quality monitor: a WEMOS LOLIN S2 Mini (ESP32-S2) powered from its own USB-C socket, with every sensor on one I2C bus. No M8 connector, no battery or solar sense.

- **Enclosure:** [`enclosure/`](enclosure/README.md): front cover and back case to print, 1:1 drawings, the interactive 3D view and the module layout editor.
- **Firmware:** [`/firmware/modular/indoor/`](../../../firmware/modular/indoor/platformio.ini), env `modular-indoor-lolin-s2-mini`.

## Parts

| Part | Function | I2C address | Supply |
| --- | --- | --- | --- |
| WEMOS LOLIN S2 Mini | Controller. ESP32-S2, D1-mini outline 34.3 × 25.4 mm, native USB-C, PCB antenna, ME6211 3.3 V LDO. | — | USB-C 5 V |
| SPS30 | Particulate matter, I2C mode (SEL to GND before power-up). | 0x69 | 5 V from the S2 Mini **VBUS** pin; logic 3.3 V; I2C max 100 kHz |
| SCD41 module | CO₂. | 0x62 | 3.3 V (peak about 205 mA) |
| SHT45 module | Temperature / humidity. Feed VIN from 3.3 V, leave 3Vo open. | 0x44 | 3.3 V |
| SGP41 module | VOC / NOx. | 0x59 | 3.3 V into VIN |
| 1.3" OLED (optional) | Display. The firmware does not drive it yet. | 0x3C | 3.3 V |
| R1, R2 | I2C pull-ups, 4.7 kΩ from SDA and SCL to 3.3 V, as on the outdoor sheet. | — | 3.3 V |

Module photos and datasheet notes are in the outdoor README's parts table; the photos are in [`../common/docs/images/`](../common/docs/images/).

## Wiring

| S2 Mini pin | Goes to |
| --- | --- |
| **33** (SDA) | SDA of the SPS30, SCD41, SHT45, SGP41 and OLED; R1 to 3V3 |
| **35** (SCL) | SCL of the same modules; R2 to 3V3 |
| **VBUS** | SPS30 VDD (5 V) |
| **3V3** | VIN / VCC of the SCD41, SHT45, SGP41 and OLED; R1, R2 |
| **GND** | GND of every module, and SPS30 SEL |

These are the Arduino-ESP32 2.0.17 `lolin_s2_mini` default Wire pins, the same as the outdoor S2 Mini image. The board's VBUS pin is tied straight to the USB-C connector, which is fine here because nothing else feeds it (the outdoor version needs a Schottky there for its M8 supply). Leave GPIO0, 3, 4, 5, 7, 9, 11, 12, 15, 37 and 39 free; the outdoor README's variant C section says why.

## Firmware

```
pio run -d firmware/modular/indoor -e modular-indoor-lolin-s2-mini            # build
pio run -d firmware/modular/indoor -e modular-indoor-lolin-s2-mini -t upload  # flash
```

Run these from the repository root. The env extends the shared `[modular_base]` in [`/firmware/modular/common.ini`](../../../firmware/modular/common.ini) (I2C at 100 kHz, 200 ms clock-stretch timeout, SPS30 always on) and adds the S2 Mini pins and `AG_MODULAR_INDOOR=1`. It defines no battery, solar or USB-present ADC pins, so the sketch skips those readings.

The first upload needs ROM download mode, because the S2 Mini has no USB-UART chip: hold button 0, tap RST, release RST, then release button 0. Later uploads switch the board into download mode by themselves. Wi-Fi is set up through the captive portal (`airgradient-<serial>`, password `cleanair`); the ESP32-S2 has no Bluetooth.
