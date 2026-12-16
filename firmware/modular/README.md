# Modular monitor firmware

Build profiles for the [modular monitors](../../hardware/modular/README.md). Each version is its own PlatformIO project, and both use the library in `src/`. The outdoor version builds the One Open Air sketch (`examples/OneOpenAir`), with firmware updates from this repository's GitHub releases; the indoor version builds the same sketch as an AirGradient ONE (OLED, LED bar, button) with firmware updates from this repository's GitHub releases, on a LOLIN S2 Mini or S3 Mini.

| Path | Contents |
| --- | --- |
| [`common.ini`](common.ini) | `[modular_base]`: platform, partitions, shared build flags (I2C 100 kHz, 200 ms clock-stretch timeout, `AG_MODULAR_I2C`, SPS30 always on) and library dependencies. Both projects include it with `extra_configs`. |
| [`outdoor/platformio.ini`](outdoor/platformio.ini) | `[modular_outdoor]` adds the M8 sense dividers and `AG_GITHUB_OTA` (tags `outdoor-v*`, one release file per image named by each env's `AG_GITHUB_OTA_ASSET`; merging a new [`outdoor/VERSION`](outdoor/VERSION) into dev makes `.github/workflows/release-outdoor.yml` tag and publish the release). Envs `modular-outdoor-lolin32` (same image as `-esp32-d1mini` and `-lolin32-lite`), `modular-outdoor-esp32s3-n16r8`, `modular-outdoor-lolin-s2-mini`. Hardware: [`hardware/modular/outdoor/`](../../hardware/modular/outdoor/README.md). |
| [`indoor/platformio.ini`](indoor/platformio.ini) | Envs `modular-indoor-lolin-s2-mini` and `modular-indoor-lolin-s3-mini` (LOLIN S3 Mini, I2C on GPIO35/36, NimBLE for Bluetooth setup): `src_dir` is `examples/OneOpenAir`; `AG_MODULAR_INDOOR=1` selects board type `ONE_INDOOR` with each board's pins, `LED_BAR_PIN=18` / `LED_BAR_COUNT=11` the LED bar, `AG_GITHUB_OTA` the firmware updates from GitHub releases (tags `indoor-v*`; merging a new [`indoor/VERSION`](indoor/VERSION) into dev makes `.github/workflows/release-indoor.yml` tag and publish the release). Hardware: [`hardware/modular/indoor/`](../../hardware/modular/indoor/README.md). |
| [`tools/gen_ca_bundle.py`](tools/gen_ca_bundle.py) | Makes `examples/OneOpenAir/GitHubCaBundle.h`, the root certificates the GitHub updates trust (from certifi / Mozilla). |

Build from the repository root with `-d`:

```
pio run -d firmware/modular/outdoor -e modular-outdoor-lolin32
pio run -d firmware/modular/indoor  -e modular-indoor-lolin-s2-mini
pio run -d firmware/modular/indoor  -e modular-indoor-lolin-s3-mini
```

In VS Code, open `firmware/modular/outdoor` or `firmware/modular/indoor` as the PlatformIO project. Each project keeps its own `.pio/` build folder. The root `platformio.ini` keeps the Open Air (`esp32-c3`) and `esp8266` envs.

Paths in `common.ini` are relative to the project folder: `src_dir` and the partition table point three levels up, and the library is linked as `aglib=symlink://${PROJECT_DIR}/../../..`.

The envs were renamed in this split: `modular-lolin32` is now `modular-outdoor-lolin32`, and so on. A device already flashed is not affected.
