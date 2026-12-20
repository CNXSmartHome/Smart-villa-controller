# Handoff to Codex — F16: force the build target for SVC-100 DIN EVT (R7I)

**Owner: Codex. Claude does not change firmware.** Priority: Prototype Release Blocker (B2: firmware bench build).

## Problem (from the R7H review)
- The common `sdkconfig.defaults` has `CONFIG_IDF_TARGET="esp32s3"`.
- `config SVC_TARGET_SVC100_DIN_EVT` (`components/svc_hal/Kconfig`) has **no `depends on IDF_TARGET_ESP32`**.
- `components/hal_svc100din` has no compile-time target guard.
- If someone builds with `sdkconfig.defaults.svc100din` and forgets `set-target esp32`, the build may target esp32s3 with the DIN pin map. GPIO23 does not exist on S3, and the strap/flash pins differ.
- Hardware fact: U2 = **ESP32-WROOM-32UE-N4** (classic ESP32, 4 MB, no PSRAM). The pin map matches the R7I netlist 23/23.

## Required (Codex decides the details)
1. Kconfig: `config SVC_TARGET_SVC100_DIN_EVT` → `depends on IDF_TARGET_ESP32`. With an S3 target, the DIN choice must not be selectable.
2. Compile-time guard in `components/hal_svc100din/hal_svc100din.c` (and/or `svc100din_board.h`):
   `#if !CONFIG_IDF_TARGET_ESP32` → `#error "SVC-100 DIN EVT requires IDF target esp32 (ESP32-WROOM-32UE-N4)"`.
3. `sdkconfig.defaults.svc100din`: state `CONFIG_IDF_TARGET="esp32"` explicitly, as documentation and a check (`set-target` still decides).
4. **Regression tests:**
   - (a) CI/script: `idf.py -D SDKCONFIG_DEFAULTS="sdkconfig.defaults;sdkconfig.defaults.svc100din" set-target esp32s3 build` must **fail**, or must end up without `CONFIG_SVC_TARGET_SVC100_DIN_EVT=y` (fail closed, without silently falling back to another board).
   - (b) The same command with `set-target esp32` must **succeed**, and the generated `sdkconfig` must contain `CONFIG_IDF_TARGET="esp32"`, `CONFIG_SVC_TARGET_SVC100_DIN_EVT=y` and `CONFIG_ESPTOOLPY_FLASHSIZE_4MB=y`, with `CONFIG_SVC_TARGET_KINCONY_A8` unset (also covers F10).
   - (c) Host test / static check: the DIN profile header names only GPIOs that exist on classic ESP32 (not 6–11), matching `svc100din_board.h`.
5. Record the result in the FW doc and AI_TASK_QUEUE.

## Out of scope
No change to the pin map, the board profile, or the target of the Rev A / KinCony builds.
