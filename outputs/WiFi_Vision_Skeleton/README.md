# WiFi Vision / Skeleton v2.0

Linux-first, PC-only experimental Wi-Fi sensing. No ESP32, camera, GPU, cloud, paid API, or Python packages. Includes a live RF dashboard, calibration, CSI feature extraction, a small supervised activity classifier, and animated stick-figure templates.

**Important distinction:** The avatar is an animation representing a guessed activity, not recovered joint coordinates, a photograph, a floor plan, or proof a human is present. The basic RSSI mode cannot distinguish people, pets, fans or interference. It only shows an unclassified movement animation when radio variation crosses the calibrated threshold. The app never identifies or locates a person. Use on your own network and in spaces where everyone involved has given informed consent. Do not rely on this for security, emergencies or fall detection.

## Room monitor

Start with `./start.sh` and open the home page. A 20-second automatic baseline gives an initial signal-change display. **Test this room** starts an 80-second guided check. Allow eight seconds to get in position, then alternate nine seconds still and nine seconds walking across the same spot for four rounds. Optional tones use a low pitch for still and a high pitch for walking. Follow the screen if your browser mutes sounds.

The first two rounds select a signal input and a threshold. The first method measures the range of a three-second window after trimming one reading from either end. The detector also measures repeated changes by averaging absolute differences between successive instant readings about half a second apart, with a 6 dB cap per step. This helps distinguish a single shift from repeated fluctuations. The score must persist for about half a second. If the peaks overlap, the second method checks for a fall in the eight-second mean of instant RSSI. It requires a gap of at least 1 dB between the weakest still mean and the strongest walk mean. It triggers when the mean falls past the midpoint and drops by at least half the gap (minimum 1 dB) from a recent quiet high for about half a second. It needs a return to the quiet level to trigger again. If the whole link stays slightly weaker for 30 seconds, the quiet reference can adjust by up to 3 dB, with a stricter 1.5 dB minimum drop. A larger shift may require a fresh test.

Rounds three and four check the chosen setting. Both walking prompts must trigger and both still prompts must stay quiet. The drop method also checks that the final mean in each prompt falls on the expected side of the midpoint. A successful profile is used until a link change, signal loss or restart. A failed retry leaves an earlier active profile in place. The prompts supply the labels. The test only has meaning if you follow them. Walking across the path between separated devices is a useful way to test a location. The monitor cannot measure your distance, identify people or verify that movement caused a change.

After a complete live trial, **Save test readings** downloads the raw RSSI readings, times relative to the start, a hash of the link identifier and the test result. The service retains only its latest trial in memory. To recheck a saved trial on the same link, run `./start.sh --room-trial /path/to/room-test.json`. The software recomputes the verdict and rejects failed trials.

### Reuse the latest successful room test

Run `./start-room.sh` from this directory to recheck the walk test with the router moved away from the PC in `../room-test-new-position.json` and resume monitoring. This local recording contains relative times, signal readings and a hash of the link identifier. It must match the active adapter, router and frequency. This replays the test only at startup and then uses fresh readings for the live counter. The last two check walks reached 6 dB and both still periods reached 4 dB against a threshold of 5 dB. This is a short trial and surroundings may change. Run `./start.sh` to start fresh with another setup. If you move either device, run a fresh room test.

The **Signal details & log** link opens the original dashboard at `/details`. Its calibration, RF counter and CSV refer to its separate signal checks. The live count is per session. New grouped room alerts are also appended to `../history/room-alerts.jsonl`. Use the guided test on the home page to evaluate motion at your chosen spot.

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
- WiFi Sense (signal variance on an associated macOS link): https://github.com/sidhantbas/wifisense
- WiFi RF Sensing (per-frame RSSI in monitor mode and repeatable labelled recordings): https://github.com/keyuraghao/wifisense
- Espressif ESP-CSI (packet-level sensing with an ESP32): https://github.com/espressif/esp-csi

Real pose estimation is a separate future research project that requires suitable radio measurements, synchronized joint ground truth, a validated model, and rigorous testing. This project does not claim to provide it.

### Avatar timing

On the details page a trained room setting drives the illustrative avatar. The raw change bar reacts to successive instant readings before the slower detector confirms an alert. The bar is scaled to 10 dB. It cannot show which body part moved. The figure clears shortly after the score falls below threshold. The room counter groups nearby triggers over three seconds. The separate RF log retains its own thresholds and timing.

For the Instant room setting, an amber figure previews a signal change when the trimmed instant range reaches the room threshold and the driver average or beacon range reaches 2 dB. A preview can disappear without an alert. Only the sustained room detector turns the figure teal and contributes to the room count. The detailed RF counter is under Radio telemetry when the room detector is trained.

### Checking instant readings

The Instant detector keeps its learned cutoff. It also requires a rise and a fall of at least 2 dB between samples in the three-second window. Each available driver and beacon average must show a sustained trimmed range of at least 2 dB. These readings come from one adapter and can reflect the same interference. The filter can miss movement that produces a steady shift. The recorded test includes raw peaks and separately filtered instant peaks. An orange preview can disappear without producing a counted alert.

### Chair position

The local chair recording in `../chair-test.json` has four sitting and standing pairs. The model uses the final five seconds of each hold. When variation in the driver average separates the two postures in development checks, the detector compares its five-second standard deviation with a cutoff between the class medians. Readings within 0.10 dB of that boundary or above 3 dB return Uncertain. The fallback requires agreement from two of three signal levels. Room alerts are separate.

These estimates assume that one person is at this chair. Stillness, nearby movement, interference or a vacant chair can produce the same readings. Replaying the second saved trial during development gave five correct, two wrong and one uncertain result. Fresh validation is still needed.

### Silent chair test

Open `/chair` and select **Start silent test**. After five seconds to get seated, the page alternates SIT DOWN and STAND UP every nine seconds. It shows four rounds, a countdown and the next instruction. Switching tabs or losing the sensor pauses the test. Resume repeats the interrupted step. The result table uses the last available estimate before each instruction ends. It assumes you followed each prompt. The page saves the latest completed test in `../chair-latest.json`, after saving the previous and new contents separately in `../history/`. It includes the estimates, last five seconds of each hold, a link hash and time. The test leaves the model unchanged. A reload restores the latest saved score on this link. The server keeps a temporary sample buffer and rejects expired, disconnected or duplicate samples.

### Faster posture display

With a variation model, the detector also checks the last three seconds. Two agreeing estimates at least 450 ms apart can update the pose early. Close calls fall back to the five-second estimate. A valid posture takes priority over generic activity animation, with movement alerts still shown below the figure.

### Posture stability and model comparison

The live variation model waits for a changed estimate to persist for 0.45 seconds before switching an established label. Disconnects still clear the display. The optional recordings in `../chair-training.json` are combined with the original training recording to compare signal variation and differences between the three readings. This alternative model is available only as the experimental field in the local chair API. On a new four-round test it scored 2/8 against 4/8 for the existing variation model. It does not drive the avatar. The standing estimate remains unreliable. The desktop silent test compares the displayed guess with the unfiltered baseline in its local recording.

### Posture audit

Flat driver averages can occur while seated or standing. When the five-second driver average has zero variation the posture now clears to Uncertain. A flat short window cannot override the longer window. While waiting for a changed label, the old estimate expires after 0.9 seconds without support. The dashboard receives chair, room and RF data together. The development checks are feature checks on the original training recording and are not live accuracy scores.

New silent tests save a timeline of sensor readings and displayed estimates (milliseconds relative to the first endpoint) with matching hold endpoints. This includes up to 14 seconds before the first endpoint to capture the start of the test and preceding model context. Earlier summaries retained just the last five seconds per hold, so they may not reproduce the original display state exactly.

### Four-second Wi-Fi pattern test

Use `./start-room.sh` to load the high-rate experiment from `../chair-pattern-1797447903.json` on the matching link. The extra reader queries this PC's associated station about ten times per second and skips polls with unchanged receive counters. It uses signal medians, percentile ranges, successive differences and differences between the three readings. The original experiment fitted only the first six holds. The six later prompts included repeated positions. Four endpoints matched (3/3 sitting, 1/3 standing), compared with two using the prior model. No reliable standing or occupancy detection has been established. The live display withholds flat and stale estimates. The previous posture algorithm runs in parallel in the chair API's previous field. The five-second low-rate log cannot recreate the high-rate stream.

Run `python3 -B chair_lab.py` to repeat the silent 12-step experiment in a GTK window. Each run saves its own local file. It does not replace the active calibration. To revert to the previous method, restart with `./start.sh --room-trial ../room-test-new-position.json` without the chair pattern option.

### Empty-chair filter

The room launcher passes an empty-chair file via `--chair-empty`. To capture a replacement run `python3 -B chair_empty.py`, follow the silent countdown and update the launcher with the new file. Repeat after moving the router, chair or adapter. The link hash cannot detect changes in placement.

The first eight four-second blocks supply the empty reference. The last four are for replay. The filter compares the median of three signal medians with empty and occupied levels. It withholds guesses within a 1 dB decision margin or over 4 dB from both sets. A recent 1.2-second match can clear the figure early. Room alerts still count independently. A match cannot establish absence. If the reference fails to load, the console warns and the posture model runs without this filter.

After five successive readings near the empty reference, the posture window excludes that run and earlier readings. It needs at least 3.4 seconds of fresh evidence to show a pose again. A change of 4 dB or more between the recent and full window medians also hides the figure until the signal settles. These checks do not change the room alert threshold.

The room launcher now passes `--chair-pairs ../chair-pairs-1797449485.json`. This adds eight prompted nine-second holds to the twelve earlier examples. The final four seconds of each hold supply the features. The live detector compares the nearest seated and standing examples using scaled differences across all eleven features. It withholds similar or distant matches. Both postures produced −56 dBm, so the single-level standing override has been removed. Omit the pairs option to use the original six-hold pattern model. Saved predictions are excluded from training. The prompt labels assume the user followed the screen.

The details dashboard uses /api/state to recompute posture from the latest station readings. The displayed age measures the newest station reading at response time. It excludes browser rendering and the time needed for a posture change to dominate the four-second window. Four successive readings shifted by at least 4 dB in one direction can clear a stale pose early. The room API and silent tests retain the half-second snapshots for reproducible scoring.

### Seated hand training

Run `python3 -B hand_test.py` with the room service already running. The silent desktop test gives 10 seconds to sit, followed by 15 six-second instructions. Keep your torso still and lift the named hand beside your head. Keep the other hand in your lap. BOTH DOWN means rest both hands in your lap. Close the window to cancel. The file `../hand-<time>.json` stores local Wi-Fi measurements and prompted labels. Each example uses the last four seconds of a hold.

To load a recording, pass `--hand-trial ../hand-<time>.json` once in the room launcher. The server checks the Wi-Fi link and rebuilds the model from the first nine holds. Each of the last six prompts is checked separately. Both right-hand examples must match, and both hands-down and both left-hand examples must be rejected without uncertain results. Otherwise the details dashboard shows an inconclusive calibration and leaves the avatar unchanged. A passing result enables an experimental hand estimate only when the posture estimate is Sitting. The avatar is illustrative. A radio pattern cannot verify which limb moved.

For a second approach use `python3 -B hand_test.py --paired`. It takes about 70 seconds. Each pair starts with both hands down for three seconds, then a three-second prompt. The model compares the last two seconds of each half. The first six pairs train it, and four additional pairs check it against two right-hand raises, a left-hand raise and keeping both hands down. It uses the same launcher option. The paired model estimates a change over five seconds. It cannot show a raised hand continuously after it becomes stationary. The chair model is kept separate.

### Combined hand preview

The room launcher passes both saved hand sessions using two `--hand-trial` options. It compares variation and differences between the three Wi-Fi readings in two-second windows. The model checks each session using the other as training data, then fits both together. A preview requires matches in both sessions, at least five of ten right-hand endpoints and no false right-hand matches among the 25 other endpoints. These criteria were developed using the same recordings and are exploratory. They do not establish live accuracy.

On the details page, a possible right-hand raise appears only during a seated estimate after 0.6 seconds of sustained matches. Stale readings, a lost match or a posture change clear the preview. Short raises may be missed, and a match can appear during a transition or while hands are down. The hand estimate never changes the chair model or the room counters. Remove both hand options to disable the preview.


### Retaining local recordings

The updated server saves completed or stopped guided room trials, range CSVs with readings, chair reports, and completed CSI feature trials under `../history/`. Grouped room alerts use their own append-only JSONL file, distinct from the optional RF CSV. The app does not load history automatically as training. Incomplete trials do not certify a model. Resetting a detector or starting a new test changes the live session. It does not purge history. Desktop recordings use exclusive file creation and get a unique suffix if a name is already taken. Files stay on the Linux filesystem. Monitor free space over time. A crash, forced termination, storage failure or cancelled desktop test can still leave an unfinished recording unavailable. A local backup cannot protect against losing the disk.

### Downstairs to first-floor preview

On the matching Airtel link, the room launcher selects the saved stairs recording. On the previous link it resumes that link's room calibration. Restart the launcher after switching networks. The route method compares the ordered driver and beacon averages in 12 bins at five durations from 80% to 120% of the recorded walk. The first 15 seconds of the recording are excluded. Two successive checks must reach 75 similarity points and both channels must fit the forward template better than its reversal. One match lights the stairs illustration for six seconds. A cooldown groups repeated matches. Matches go into separate route-match files under history. The ordinary room log still records generic signal changes in the background. Only route matches drive the main counter in this mode. This is a single-example experiment, with no independent arrival or descent recordings. A reversed trace is only a software check. The display cannot establish actual floor, identity, occupancy or direction.

### Three-walk experimental approach alert

Multiple --stairs-trial arguments select the fast relative beacon matcher. A single argument selects the previous 12-bin template method. The new method requires a stable local baseline and a dip in beacon level with supporting driver strength. A sustained recovery after the dip must increase the mean by at least 0.75 dB and stay at least 1 dB higher on 65% of samples. It uses about one third of the median walk duration for confirmation, bounded to 8–10 seconds. Pending checks and rejected candidates leave the displayed score at zero. Only a counted match lights the figure. The high-rate reader runs only on the matching link. The three recorded walks informed the feature choice. A match does not verify direction, floor, identity or arrival.

### Diagnose a missed stair match

With the multi-walk launcher, refresh the PC details page at http://127.0.0.1:8765/details. The line below the count tracks the time since the beacon receive counter last advanced. New packets can arrive without a beacon update. This warning describes measurement quality and leaves the matching rule unchanged.

Click **Save recent walk** on the PC within five minutes of an attempt. The PC keeps a rolling buffer in memory while the service runs. A click writes the available portion to a new private `../history/stair-debug-*.json` file. This does not add training examples. Restarting clears the buffer. The phone mirror has no saving control. Guided stair files now include separate packet and beacon counters for each recorded row.

The diagnostic file labels itself unlabelled. The `columns` field describes each sample. The dip check shows the first unmet condition or a queued candidate. Recovery checks can finish on a later sample. Their field order appears in `recovery_columns`. Gaps mark interruptions. Use elapsed times relative to start_unix. Never assume an unchanged beacon average is an independent new reading just because the packet count increased. No floor or direction follows from one matched event.

### Self-service stair tests

After a reboot, open a terminal here and run `./start-stair-tests.sh` once with the PC connected to the original Wi-Fi. The PC page is http://127.0.0.1:8765/details. Open the private link printed by the launcher on the phone using the same trusted home network. This plain HTTP link lets the holder see the live page and start or stop a test. Each launch generates a new link. Stop the test before closing the launcher. The phone listener exits if the network changes.

Start test at the router or select the extra 45 seconds when starting at the PC. Follow the 15-second still period and walk at the on-screen cue. Stop & save on either device when safely at the PC. Press Start next test to repeat. Each run creates a private guided-stair JSON file in ../history, separate from all training inputs. Stop during countdown saves an incomplete run. The walk times out and saves after 180 seconds. Reloading a page does not stop the timer. The most recent result counts only matched dips starting after the cue. The regular route counter covers the whole server session. Changing the data collection timing or short gaps can affect detection. An event cannot prove direction or identity.

### Live detector comparison and test history

Both stair pages show two monitors. Main drives the route count, stars and figure. Experimental uses the same fresh-beacon checks and recovery rule but compares the driver reading to its own rolling median, instead of limiting it to 1 dB above the beacon baseline. This may admit extra unrelated events. The two live counters start at zero on each restart.

During a walk, the comparison shows time after the cue for matches whose dips began after that cue. Each saved attempt includes experimental match times. The history lists up to the last twelve attempts on this link, including limited and stopped runs. Older attempts retain their actual main result and show a separate experimental replay, starting with an empty detector, which can differ from continuous monitoring. The main reason is a summary of signal checks. It cannot establish location, direction or whether anyone walked.

### Adaptive recovery comparison, 18 December

The second live detector now runs adaptive-recovery-v1. Main keeps its original fixed decision. For a supported dip, Adaptive requires the same overall mean gain of at least 0.75 dB. It can reduce the required fraction above baseline +1 dB from 65% to 55% when both halves of recovery have enough fresh readings, the second half averages at least 1 dB above baseline and 0.5 dB higher than the first half, and at least 75% of the second half is elevated. Otherwise it keeps 65%. Dips supported only by the driver's own rolling median require a full 1 dB mean gain and 65% coverage. Stale data checks, timing and cooldown still apply.

New guided files store the detector version in comparison_method, match times in relative_hits and the accepted path in adaptive_hit_types. Earlier saved comparison data remains unchanged. The Adaptive column replays any file without this version. Main always displays its recorded result. The older project archives reflect the versions available when created. Use python3 -B evaluate_recovery.py here to recompute the rule comparison against the current files.

### Seated PC checks and Adaptive v2

Press **PC check · 90 s** when seated at the PC and the stairs are clear. Use the PC normally. The timer starts immediately and automatically saves under pc-control-*.json. If someone uses the stairs, stop early so the attempt is marked incomplete. A match during this check warrants review. The label records the intended activity and cannot verify what occurred. The test history keeps walk and PC check numbers separate. A dip must start after the check begins and its decision must finish before the timer ends.

Adaptive v2 uses 75% instead of 65% sustained coverage only for the branch relying on the driver's own baseline. Main and the other Adaptive branches retain their existing thresholds. Any previous Adaptive results displayed under this version are labelled Replay. The original files remain unchanged.
