AirGradient Arduino Library for ESP8266 (Wemos D1 MINI) and ESP32 (ESP32-C3 Mini)
=====================================================================================================

This is the code for the AirGradient open-source indoor and outdoor air quality monitors with ESP8266 / ESP32-C3 Microcontrollers.

More information on the air quality monitors and kits are available here:
Indoor Monitor: [https://www.airgradient.com/indoor/](https://www.airgradient.com/indoor/)
Outdoor Monitor: [https://www.airgradient.com/outdoor/](https://www.airgradient.com/outdoor/)

This library supports the following sensor modules:
- Plantower PMS5003
- Plantower PMS5003T
- SenseAir S8
- Sensirion SGP41
- Sensirion SHT40

## Modular monitors (this fork)

This fork adds DIY monitors wired from off-the-shelf modules instead of an AirGradient PCB. They use this library with every sensor on one I2C bus (both run the ONE / Open Air sketch: the outdoor version as an Open Air, the indoor version as a ONE): Sensirion SPS30 (particulate matter), SCD41 or SCD30 (CO2), SHT45 (temperature / humidity) and SGP41 (VOC / NOx). They are not AirGradient products and are not supported by AirGradient.

| Version | Controller and power | Hardware | Firmware profile |
| --- | --- | --- | --- |
| Outdoor | WEMOS LOLIN32 / ESP32 D1 mini, ESP32-S3 N16R8 or WEMOS LOLIN S2 Mini. USB or M8 5 V, with battery and solar sense on the M8. | [`hardware/modular/outdoor/`](hardware/modular/outdoor/README.md): KiCad schematics, wiring, outdoor enclosure | [`firmware/modular/outdoor/`](firmware/modular/outdoor/platformio.ini) |
| Indoor | WEMOS LOLIN S2 Mini, USB-C powered, 1.3" OLED, 11-LED bar. Runs the ONE sketch, updates itself from this repository's GitHub releases; DIY PRO 4.2 build kept as a fallback. | [`hardware/modular/indoor/`](hardware/modular/indoor/README.md): parts, wiring, wall enclosure with a 3D viewer and a module layout editor | [`firmware/modular/indoor/`](firmware/modular/indoor/platformio.ini) |

Each version is its own PlatformIO project, and both share [`firmware/modular/common.ini`](firmware/modular/common.ini). Build from the repository root:

```
pio run -d firmware/modular/outdoor -e modular-outdoor-lolin32
pio run -d firmware/modular/indoor  -e modular-indoor-lolin-s2-mini
```

Overview of both versions: [`hardware/modular/README.md`](hardware/modular/README.md). Firmware profiles and env names: [`firmware/modular/README.md`](firmware/modular/README.md).

## Important information

Make sure you have exactly the versions of libraries and boards installed as described in the comment section of the example files.

If you have an older version of the AirGradient PCB not mentioned in the example files, please downgrade this library to version 2.4.15 to support these legacy boards.

### Release Process

Releases published on GitHub are **not immediately deployed to all devices in the market**. Each release first goes through internal testing, including limited deployments in select locations to verify stability and functionality.

If the tests pass, the firmware is then made available for:
- **FOTA (Firmware Over-The-Air) updates** from AirGradient dashboard
- **Manual flashing** via [Airgradient](https://www.airgradient.com/documentation/firmwares/) website

Each GitHub release note will also include the planned rollout date for wider availability.

## Help & Support

If you have any questions or problems, check out [our forum](https://forum.airgradient.com/).

## Development

* See [compilation instructions](/docs/howto-compile.md) for details about how to customize AirGradient's firmware and flash it to your device.

## Over the air (OTA) updates

* See the [OTA Updates documentation](/docs/ota-updates.md) for details about how AirGradient monitors receive over the air updates.

## API documentation

* [Local server API documentation](/docs/local-server.md)
* [AirGradient Cloud server API documentation](https://api.airgradient.com/public/docs/api/v1/).

## The following libraries have been integrated into this library for ease of use

- [Adafruit BusIO](https://github.com/adafruit/Adafruit_BusIO)
- [Adafruit NeoPixel](https://github.com/adafruit/Adafruit_NeoPixel)
- [Adafruit SH110X](https://github.com/adafruit/Adafruit_SH110X)
- [Adafruit SSD1306 Wemos Mini OLED](https://github.com/stblassitude/Adafruit_SSD1306_Wemos_OLED)
- [Adafruit GFX Library](https://github.com/adafruit/Adafruit-GFX-Library)
- [Sensirion Gas Index Algorithm](https://github.com/Sensirion/arduino-gas-index-algorithm)
- [Sensirion Core](https://github.com/Sensirion/arduino-core/)
- [Sensirion I2C SGP41](https://github.com/Sensirion/arduino-i2c-sgp41)
- [Sensirion I2C SHT](https://github.com/Sensirion/arduino-sht)
- [WiFiManager](https://github.com/tzapu/WiFiManager)
- [Arduino_JSON](https://github.com/arduino-libraries/Arduino_JSON)
- [PubSubClient](https://github.com/knolleary/pubsubclient)

## License
CC BY-SA 4.0 Attribution-ShareAlike 4.0 International License
