# WiFi Vision / Skeleton v2.0

Linux-first, PC-only experimental Wi-Fi sensing. No ESP32, camera, GPU, cloud, paid API, or Python packages. Includes a live RF dashboard, calibration, CSI feature extraction, a small supervised activity classifier, and animated stick-figure templates.

**Important distinction:** The avatar is an animation representing a guessed activity, not recovered joint coordinates, a photograph, a floor plan, or proof a human is present. The basic RSSI mode cannot distinguish people, pets, fans or interference. It only shows an unclassified movement animation when radio variation crosses the calibrated threshold. The app never identifies or locates a person. Use on your own network and in spaces where everyone involved has given informed consent. Do not rely on this for security, emergencies or fall detection.

## 1. Start on Linux

Extract this ZIP, open the extracted folder in a terminal, and run:

```sh
python3 vision.py --diagnose
python3 vision.py --demo
```

Open http://127.0.0.1:8765/ if the browser does not open. Demo cycles through quiet, walking, jumping, running and sitting. All demo values and poses are explicitly synthetic. Stop it with Ctrl+C. No driver or radio access is needed for demo.

For a live connection, connect your Linux PC to the ground-floor router by Wi-Fi (not only Ethernet). Python 3.10+ and `iw` are recommended. On Debian/Ubuntu, if `iw` is missing, `sudo apt install iw`. Do not run the dashboard as root.

```sh
python3 vision.py --check
python3 vision.py
```

If needed, select the actual interface shown by `iw dev`, e.g. `python3 vision.py --interface wlp2s0`. If port 8765 is occupied use `--port 8766`. `./start.sh` accepts the same options. Windows basic RSSI also works via English `netsh`; run `py -3 vision.py` on a PC with Python and an associated Wi-Fi adapter (Windows may require WLAN/location permission). CSI capture is Linux-first.

Press **Calibrate quiet link**. Keep the sensing area quiet during the 5-second preparation and 20-second calibration. With a consenting participant, try a few walks across the radio path. If motion score exceeds threshold repeatedly, the generic animated avatar appears. No alert means no detected disturbance, not absence of people. Driver RSSI may be rounded, averaged, or stale, so a good RSSI link is not proof of a usable motion sensor.

## 2. Your two-floor layout

The first target is simply whether your ground-floor router and first-floor Linux PC have a sufficiently sensitive link. Begin with a same-room test, then repeat quiet and walking trials in your intended layout. Reinforced concrete, distance and multipath can create blind spots. A strong 2.4 GHz link may penetrate better; 5 GHz may offer richer CSI. Neither guarantees staircase coverage. Keep both endpoints fixed. Do not change the router into monitor mode: a normal access point can transmit sensing signals. Monitor mode is not CSI access. A single link cannot reliably establish the direction of travel or floor location. A second PC could add an independent link in future; this version does not fuse links or track location.

## 3. Advanced CSI mode (hardware-dependent)

RSSI is one coarse strength number. CSI exposes per-subcarrier complex measurements; this app extracts grouped amplitude shape and packet-to-packet changes. For activity labels, you need **live CSI from your own authorized transmitter**. It is not extracted by `iw` or enabled merely by router monitor mode.

Identify your Linux chipset and driver (`--diagnose`, `lspci -nnk`, `lsusb`, `iw dev`, `uname -r`). FeitCSI documents Intel AX200 / AX210 support with a customized iwlwifi driver. Other chipsets need different supported tools/adapters; their formats are not implemented. Do not install custom drivers blindly. Use official documentation and verify kernel compatibility, secure boot requirements, a recovery path, and whether your adapter can receive a consistent stream from your access point. A driver replacement can disrupt Wi-Fi. This ZIP does not install drivers, configure interfaces, inject frames, capture third-party traffic, or bundle FeitCSI itself. It does not need router changes.

Official documentation:
- https://feitcsi.kuskosoft.com/
- https://feitcsi.kuskosoft.com/installation_and_upgrade/
- https://feitcsi.kuskosoft.com/command_line_interface/
- https://feitcsi.kuskosoft.com/csi_format/

Using the official tool's CSI extraction-only workflow, select your own transmitter, a fixed frequency, width and frame format. Start the dashboard **before** creating a fresh capture. Replace the example source MAC with your authorized transmitter's real MAC. `iw dev <interface> link` can show the associated AP address before setting up a capture.

```sh
python3 vision.py --csi-file room-new.dat --source-mac aa:bb:cc:dd:ee:ff
```

In the official capture tool select `room-new.dat` as the raw output path (same absolute path as the dashboard expects). No existing nonempty captures are accepted at launch; this prevents replaying recordings as live measurements. The app reads the documented 272-byte header and little-endian 16-bit I/Q data, filters source MAC and locks to the first compatible antenna/subcarrier/frame format. A capture with mixed formats may have too few matching frames. Start a new capture after changing hardware or channel. Sustained missing readings or a link change invalidate calibration and all trained examples. Capture files can grow; stop FeitCSI separately and delete files you no longer need.

For training, the app requires a reasonably continuous CSI stream: at least 10 valid polls spanning 2.4 seconds per 3-second window, no poll gaps over 0.6 seconds, and at least 30 packet changes. These are implementation minima, not an accuracy guarantee. A faster stable rate and consistent capture format are preferable. The chart is a vector of relative amplitude groups, not spatial coordinates. No phase calibration, ranging, Doppler velocity reconstruction or RF imaging is implemented.

## 4. Train the activity classifier

Use a fixed environment and consenting participant, one activity at a time. After CSI calibration and once fresh features are available:

1. Choose **Empty sensing area** and click **Record trial**. Leave the area quiet for the preparation and 15-second recording. Repeat at least three times independently.
2. Choose Walking, Jumping, Running, Standing still, Sitting, or Stair climbing. Record at least three independent trials of each class you want to test. Change starting position/timing between repeats. Do not record dangerous actions or jump on stairs. Only choose classes that can be safely performed.
3. Click **Validate & train**. The classifier uses 12 features from separate 3-second windows, a standardized nearest-neighbor classifier, and leave-one-trial-out validation. It requires all selected classes to have at least three trials, at least one motion class and an empty class. The illustrative acceptance gate is balanced accuracy >=65% and every class recall >=50%; a failed gate leaves activity classification disabled. These arbitrary starter thresholds are not a scientific or safety certification.
4. If validation passes, try entirely new trials with different timing and (with consent) a different participant, without recording labels. Keep a separate log of correct/incorrect results. An ambiguous or out-of-distribution feature vector is rejected as unknown, and three successive matching predictions are needed to show a specific pose. The separation score is not a calibrated probability. Generic RF disturbance can still show a movement avatar.

**Do not train in the same room and assume cross-floor performance.** Room geometry, adapter, signal frequency, furniture, multiple people and interference can change the learned patterns. Stationary classes may be indistinguishable from empty. Train on your actual target configuration and do independent tests. Leave-one-trial-out avoids splitting adjacent windows from the same trial across training and test, but does not prove new-person/new-day generalization. No pretrained model or real CSI dataset is bundled. Demo data cannot train a live model. Training is held only in RAM and cleared by recalibration, signal loss, reset or restart.

## 5. Project structure and tests

- `vision.py`: local HTTP service, diagnostic, data polling, synthetic demo.
- `radio.py`: Linux iw, optional Windows netsh, FeitCSI tail reader.
- `engine.py`: calibration, feature extraction, activity training, unknown rejection.
- `dashboard.html`: SVG skeleton animation, live charts, calibration/training controls.
- `test_vision.py`: unit tests for radio parsing, calibration, model and stale-data behavior.
- `start.sh`: Linux launcher.

```sh
python3 -m unittest -v test_vision
```

HTTP binds only to 127.0.0.1; no external network requests, analytics or cloud upload. No readings saved by the dashboard. FeitCSI itself may save its raw capture separately. Stop with Ctrl+C. Do not expose this experimental service to the network.

## Research background

- FeitCSI official format and supported devices: https://feitcsi.kuskosoft.com/csi_format/ and https://feitcsi.kuskosoft.com/
- Exposing the CSI dataset (jump, walk, run, sitting and other labelled examples): https://github.com/ansresearch/exposing-the-csi
- Mitigating Data Leakage in a WiFi CSI Benchmark for Human Action Recognition: https://pmc.ncbi.nlm.nih.gov/articles/PMC11679234/
- Person-in-WiFi (research on true pose estimation with specialized data/model): https://arxiv.org/abs/1904.00276

Real pose estimation is a separate future research project that requires suitable radio measurements, synchronized joint ground truth, a validated model, and rigorous testing. This project does not claim to provide it.
