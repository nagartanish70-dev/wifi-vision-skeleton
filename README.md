# WiFi Vision Skeleton

This snapshot includes the Linux Wi-Fi sensing application, its original route map, dashboards, tests, measurement history, reports and development tools. The [application guide](outputs/WiFi_Vision_Skeleton/README.md) has more setup and signal-processing notes.

## Run the app

From the repository root, use Python 3.10 or newer.

```sh
cd outputs/WiFi_Vision_Skeleton
python3 -B vision.py --demo
```

Open [the dashboard](http://127.0.0.1:8765/) or [signal details](http://127.0.0.1:8765/details). Stop the demo with Ctrl+C.

For live measurements on Linux, use a supported Wi-Fi adapter with `iw`. The supplied `start-room.sh` and `start-stair-tests.sh` refer to the included recordings. Other networks need their own calibration. Run `python3 -B vision.py --help` for profile options. Use the phone mirror only on a trusted network and keep its generated access URL private.

## Test and replay

Run these commands inside `outputs/WiFi_Vision_Skeleton`.

```sh
python3 -B -m unittest discover -v
python3 -B evaluate_passage.py
python3 -B evaluate_direction.py
python3 -B evaluate_recovery.py
```

## Contents

- [Application](outputs/WiFi_Vision_Skeleton/) includes the original PC and mobile interfaces, guided walks, turn timing, chair and hand experiments, and automated tests.
- [Recording history](outputs/history/) contains reference and guided walks, label corrections, turn and spot checks, controls, signal traces and event logs.
- [Measurements and reports](outputs/) include the calibration files, maps, replay packages and earlier backups. The [route map](outputs/Router-to-room.png) is schematic.
- [Development archive](work/) contains earlier revisions, experimental analysis, test fixtures and debugging tools. Some scripts assume a specific machine or manage running processes. Use the current application for normal operation. Excluded attempts and pilot captures are separate from the main history.

The radio measures signal changes. The animation illustrates activity and cannot establish identity, precise position, posture or direction. Short signals, gradual rises and resumed activity are provisional. Replay measurements are development results. Only measure on networks you control with consent from everyone involved.

The snapshot omits personal video and audio, access QR codes, local credentials, caches, third-party installers and unrelated system utilities. Archived helpers use placeholders or environment variables for machine-specific access details. The earlier portable, source-only release is available at [014fa14](https://github.com/nagartanish70-dev/wifi-vision-skeleton/tree/014fa1489a8b0249f17330ef8524b9bd172beaaf).
