# Signal processing notes

Run the examples in the `app` directory. The desktop server listens on loopback.
The optional phone launcher also creates a private-network HTTP listener.
Calibration sessions and event logs can be saved locally. See the [setup guide](README.md) for storage and privacy details.

## Room monitor

A quiet baseline provides an initial reference. The guided room test alternates nine seconds of stillness and nine seconds of walking over four rounds. Follow the on-screen instructions to keep the measurements aligned with the intended activity.

The first two rounds select a signal input and a threshold. The first method measures the range of a three-second window after trimming one reading from either end. The detector also measures repeated changes by averaging absolute differences between successive instant readings about half a second apart, with a 6 dB cap per step. This helps distinguish a single shift from repeated fluctuations. The score must persist for about half a second. If the peaks overlap, the second method checks for a fall in the eight-second mean of instant RSSI. It requires a gap of at least 1 dB between the weakest still mean and the strongest walk mean. It triggers when the mean falls past the midpoint and drops by at least half the gap (minimum 1 dB) from a recent quiet high for about half a second. It needs a return to the quiet level to trigger again. If the whole link stays slightly weaker for 30 seconds, the quiet reference can adjust by up to 3 dB, with a stricter 1.5 dB minimum drop. A larger shift may require a fresh test.

Rounds three and four check the chosen setting. Both walking prompts must trigger and both still prompts must stay quiet. The drop method also checks that the final mean in each prompt falls on the expected side of the midpoint. A successful profile is used until a link change, signal loss or restart. A failed retry leaves an earlier active profile in place. The prompts supply the labels. The test only has meaning if you follow them. Walking across the path between separated devices is a useful way to test a location. The monitor cannot measure your distance, identify people or verify that movement caused a change.

After a complete live trial, **Save test readings** downloads the raw RSSI readings, times relative to the start, a hash of the link identifier and the test result. To recheck a saved trial on the same link, run `./start.sh --room-trial /path/to/room-test.json`. The software recomputes the verdict and rejects failed trials.

## Radio details

Press **Calibrate quiet link**. Keep the sensing area quiet during the 5-second preparation and 20-second calibration. With a consenting participant, try a few walks across the radio path. If motion score exceeds threshold repeatedly, the generic animated avatar appears. An alert only indicates unusual radio activity. Driver RSSI may be rounded, averaged, or stale, so a good RSSI link is not proof of a usable motion sensor.

The dashboard shows the number of RF disturbances since calibration and when the most recent one started. Sustained activity counts as one disturbance. Recalibration or signal loss clears the count. Compare a quiet observation with a few known passes to see whether this link can consistently pick up those movements.

RSSI mode compares the middle half of the signal readings in a rolling 3.5-second window. This reduces the effect of single spikes and picks up sustained signal changes. The threshold is based on variation measured during quiet calibration. A steady signal at a new level stops registering as a disturbance.

The sustained-shift reading compares the median signal in two adjacent three-second windows. It has a separate threshold learned during the same quiet calibration. **Sensitive** mode alerts on repeated changes in either reading. **Strict** mode requires repeated agreement between the readings or a strong change in one reading over several samples. Switching modes recalibrates the live link. For a range test, try repeat passes across the path between the router and PC at measured distances. A disturbance count alone does not estimate distance.

### Test a crossing point

After quiet calibration, enter the measured distance from the router and click **Start range test**. Follow the on-screen prompts for three still periods and three walks. Only move when asked to walk. The readout counts how many walking periods contained an alert and how many still periods also contained an alert. Preparation and settling periods are excluded. Changing the radio link interrupts the test. Repeat at another marked point or after repositioning the endpoints and recalibrating.

Click **Download test CSV** when the trial finishes to keep a timestamped record of its phases, raw signal readings, scores, thresholds, and alerts. The last trial stays in memory until a new one starts or the app exits. Linux links that expose an RX packet counter also show how many recent polls received additional packets. Packet activity helps diagnose an idle link, but does not establish how often the driver refreshes its aggregate RSSI. The app reads the normal associated link without generating probe traffic.

Linux defaults to the driver's averaged station RSSI when it is available. The radio panel shows the instant, station-averaged, and beacon-averaged readings the driver provides. Use `--rssi-source instant` or `--rssi-source beacon` to compare inputs on the same route. Changing the active RSSI source requires a new quiet baseline. Averaging can reduce brief jumps and may smooth brief movement as well, so compare detection with the same guided route.

For a measured setup, `--variation-ceiling 2.25` can lower the short-term threshold in Sensitive mode. It applies only to the first calibrated link using averaged RSSI during that run. A low ceiling can raise the number of alerts during still periods, so verify it with separate still and walking rounds. Strict mode uses the automatic threshold.

**Disturbance log** shows which reading triggered each recent alert and the peaks used to confirm it. Use `./start.sh --event-log wifi-disturbances.csv` to append events to a local CSV across restarts, or download the in-memory log from the dashboard. Each row records the start of one disturbance, even if the alert remains active for several readings. Alert records contain no network identifiers.

Indoor reflections make coverage dependent on the placement of both devices. A strong signal or a successful near-router test cannot establish coverage elsewhere. Start with a crossing point between the router and PC, then compare other locations using the same protocol. [People-Sensing Spatial Characteristics of RF Sensor Networks](https://arxiv.org/abs/0911.1972) · [On Multipath Link Characterization and Adaptation for Device-Free Human Detection](https://tns.thss.tsinghua.edu.cn/~cswu/papers/ICDCS15_multipath_paper.pdf)

## Advanced CSI mode (hardware-dependent)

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

## Train the activity classifier

Use a fixed environment and consenting participant, one activity at a time. After CSI calibration and once fresh features are available:

1. Choose **Empty sensing area** and click **Record trial**. Leave the area quiet for the preparation and 15-second recording. Repeat at least three times independently.
2. Choose Walking, Jumping, Running, Standing still, Sitting, or Stair climbing. Record at least three independent trials of each class you want to test. Change starting position/timing between repeats. Do not record dangerous actions or jump on stairs. Only choose classes that can be safely performed.
3. Click **Validate & train**. The classifier uses 12 features from separate 3-second windows, a standardized nearest-neighbor classifier, and leave-one-trial-out validation. It requires all selected classes to have at least three trials, at least one motion class and an empty class. The illustrative acceptance gate is balanced accuracy >=65% and every class recall >=50%; a failed gate leaves activity classification disabled. These arbitrary starter thresholds are not a scientific or safety certification.
4. If validation passes, try entirely new trials with different timing and (with consent) a different participant, without recording labels. Keep a separate log of correct/incorrect results. An ambiguous or out-of-distribution feature vector is rejected as unknown, and three successive matching predictions are needed to show a specific pose. The separation score is not a calibrated probability. Generic RF disturbance can still show a movement avatar.


## Research background

- FeitCSI official format and supported devices: https://feitcsi.kuskosoft.com/csi_format/ and https://feitcsi.kuskosoft.com/
- Exposing the CSI dataset (jump, walk, run, sitting and other labelled examples): https://github.com/ansresearch/exposing-the-csi
- Mitigating Data Leakage in a WiFi CSI Benchmark for Human Action Recognition: https://pmc.ncbi.nlm.nih.gov/articles/PMC11679234/
- Person-in-WiFi (research on true pose estimation with specialized data/model): https://arxiv.org/abs/1904.00276
- WiFi Sense (signal variance on an associated macOS link): https://github.com/sidhantbas/wifisense
- WiFi RF Sensing (per-frame RSSI in monitor mode and repeatable labelled recordings): https://github.com/keyuraghao/wifisense
- Espressif ESP-CSI (packet-level sensing with an ESP32): https://github.com/espressif/esp-csi
