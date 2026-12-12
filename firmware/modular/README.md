# Modular monitor firmware

Build profiles for the [modular monitors](../../hardware/modular/README.md). Each version is its own PlatformIO project, and both use the library in `src/`. The outdoor version builds the One Open Air sketch (`examples/OneOpenAir`); the indoor version builds AirGradient's DIY PRO 4.2 sketch (`examples/DiyProIndoorV4_2`), adapted for the S2 Mini and its I2C sensors.

| Path | Contents |
| --- | --- |
| [`common.ini`](common.ini) | `[modular_base]`: platform, partitions, shared build flags (I2C 100 kHz, 200 ms clock-stretch timeout, `AG_MODULAR_I2C`, SPS30 always on) and library dependencies. Both projects include it with `extra_configs`. |
| [`outdoor/platformio.ini`](outdoor/platformio.ini) | `[modular_outdoor]` adds the M8 sense dividers. Envs `modular-outdoor-lolin32` (same image as `-esp32-d1mini` and `-lolin32-lite`), `modular-outdoor-esp32s3-n16r8`, `modular-outdoor-lolin-s2-mini`. Hardware: [`hardware/modular/outdoor/`](../../hardware/modular/outdoor/README.md). |
| [`indoor/platformio.ini`](indoor/platformio.ini) | Env `modular-indoor-lolin-s2-mini`: `src_dir` is `examples/DiyProIndoorV4_2`; `AG_MODULAR_INDOOR=1` selects the SCD41 and SPS30 on I2C and the S2 Mini entries of the `DIY_PRO_INDOOR_V4_2` board definition. Hardware: [`hardware/modular/indoor/`](../../hardware/modular/indoor/README.md). |

Build from the repository root with `-d`:

```
pio run -d firmware/modular/outdoor -e modular-outdoor-lolin32
pio run -d firmware/modular/indoor  -e modular-indoor-lolin-s2-mini
```

In VS Code, open `firmware/modular/outdoor` or `firmware/modular/indoor` as the PlatformIO project. Each project keeps its own `.pio/` build folder. The root `platformio.ini` keeps the Open Air (`esp32-c3`) and `esp8266` envs.

Paths in `common.ini` are relative to the project folder: `src_dir` and the partition table point three levels up, and the library is linked as `aglib=symlink://${PROJECT_DIR}/../../..`.

The envs were renamed in this split: `modular-lolin32` is now `modular-outdoor-lolin32`, and so on. A device already flashed is not affected.
