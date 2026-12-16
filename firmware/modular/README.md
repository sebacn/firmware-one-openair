# Modular monitor firmware

Build profiles for the [modular monitors](../../hardware/modular/README.md). Each version is its own PlatformIO project, and both use the library in `src/`. The outdoor version builds the One Open Air sketch (`examples/OneOpenAir`), with firmware updates from this repository's GitHub releases; the indoor version builds the same sketch as an AirGradient ONE (OLED, LED bar, button) with firmware updates from this repository's GitHub releases, and keeps AirGradient's DIY PRO 4.2 sketch (`examples/DiyProIndoorV4_2`) as a fallback project.

| Path | Contents |
| --- | --- |
| [`common.ini`](common.ini) | `[modular_base]`: platform, partitions, shared build flags (I2C 100 kHz, 200 ms clock-stretch timeout, `AG_MODULAR_I2C`, SPS30 always on) and library dependencies. Both projects include it with `extra_configs`. |
| [`outdoor/platformio.ini`](outdoor/platformio.ini) | `[modular_outdoor]` adds the M8 sense dividers and `AG_GITHUB_OTA` (tags `outdoor-v*`, one release file per image named by each env's `AG_GITHUB_OTA_ASSET`; merging a new [`outdoor/VERSION`](outdoor/VERSION) into dev makes `.github/workflows/release-outdoor.yml` tag and publish the release). Envs `modular-outdoor-lolin32` (same image as `-esp32-d1mini` and `-lolin32-lite`), `modular-outdoor-esp32s3-n16r8`, `modular-outdoor-lolin-s2-mini`. Hardware: [`hardware/modular/outdoor/`](../../hardware/modular/outdoor/README.md). |
| [`indoor/platformio.ini`](indoor/platformio.ini) | Env `modular-indoor-lolin-s2-mini`: `src_dir` is `examples/OneOpenAir`; `AG_MODULAR_INDOOR=1` selects board type `ONE_INDOOR` with the S2 Mini pins, `LED_BAR_PIN=18` / `LED_BAR_COUNT=11` the LED bar, `AG_GITHUB_OTA` the firmware updates from GitHub releases (tags `indoor-v*`; merging a new [`indoor/VERSION`](indoor/VERSION) into dev makes `.github/workflows/release-indoor.yml` tag and publish the release). Hardware: [`hardware/modular/indoor/`](../../hardware/modular/indoor/README.md). |
| [`indoor-v42/platformio.ini`](indoor-v42/platformio.ini) | Fallback env `modular-indoor-v42-lolin-s2-mini`: the same hardware on AirGradient's DIY PRO 4.2 sketch (`examples/DiyProIndoorV4_2`), without LED bar or GitHub updates. |
| [`tools/gen_ca_bundle.py`](tools/gen_ca_bundle.py) | Makes `examples/OneOpenAir/GitHubCaBundle.h`, the root certificates the GitHub updates trust (from certifi / Mozilla). |

Build from the repository root with `-d`:

```
pio run -d firmware/modular/outdoor -e modular-outdoor-lolin32
pio run -d firmware/modular/indoor  -e modular-indoor-lolin-s2-mini
pio run -d firmware/modular/indoor-v42 -e modular-indoor-v42-lolin-s2-mini
```

In VS Code, open `firmware/modular/outdoor`, `firmware/modular/indoor` or `firmware/modular/indoor-v42` as the PlatformIO project. Each project keeps its own `.pio/` build folder. The root `platformio.ini` keeps the Open Air (`esp32-c3`) and `esp8266` envs.

Paths in `common.ini` are relative to the project folder: `src_dir` and the partition table point three levels up, and the library is linked as `aglib=symlink://${PROJECT_DIR}/../../..`.

The envs were renamed in this split: `modular-lolin32` is now `modular-outdoor-lolin32`, and so on. A device already flashed is not affected.
