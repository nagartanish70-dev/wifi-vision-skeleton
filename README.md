# WiFi Vision Skeleton

This local web app visualizes changes in a Wi-Fi link. It includes a room monitor, guided stair walks, a live radar, seated and standing experiments, hand prompts and a synthetic skeleton demo. The phone acts as a remote display and controller. The computer collects the signal.

The radar and avatar illustrate signal patterns. They cannot establish a person's identity, position or joint coordinates. Only run measurements on a network you control with informed consent from everyone involved. Keep security, safety and medical decisions independent of these estimates.

## Try the demo

Use Python 3.10 or newer. From the repository root, run

```sh
cd app
python3 -B vision.py --demo
```

Open [the local dashboard](http://127.0.0.1:8765/) and stop it with Ctrl+C. The demo uses generated values and needs no adapter or third-party Python packages. Use `--port 8766` to avoid an existing server.

## Live setup on Linux

Connect the computer to your router over Wi-Fi. A stable link with the router and adapter separated works best for testing. Live stair sensing needs a driver that reports station signal, driver average, beacon average and an advancing beacon receive counter. Monitor mode is unnecessary. Basic Windows signal parsing is included for English `netsh` output. The stair reader uses Linux `iw`.

On Ubuntu, the following packages cover radio access, the optional phone mirror and GTK prompts. Run the application as a regular user. All commands below assume the `app` directory.

```sh
sudo apt install iw iproute2 network-manager python3-gi gir1.2-gtk-3.0
python3 -B vision.py --diagnose
python3 -B vision.py --check
./start.sh
```

Use **Test this room** on the home page. Stay still and walk when prompted. The first two rounds choose a rule and the remaining two check it. Open [Signal details](http://127.0.0.1:8765/details) for the radio readings, quiet calibration and disturbance counter. A signal change may come from interference or unrelated movement.

## Set up the stair radar

1. Keep `./start.sh` running on port 8765. In another terminal in `app`, run `python3 -B stairs.py`. This opens a GTK window on the PC. A helper can start the capture while the walker waits at the router.
2. Stand still for 15 seconds. Walk upstairs normally. Press **ARRIVED AT PC** once safely at the PC. Repeat for at least two complete walks on the same Wi-Fi link. The route matcher requires 20–90 seconds per walk, adequate variation and continuous samples.
3. Stop the first server. Run `./start-room.sh` for the PC alone, or `./start-stair-tests.sh` for both displays. The launcher loads up to three valid local references for the connected link. If references are missing, the PC starts in room mode.
4. For phone use, open the private link printed in the terminal on the same trusted Wi-Fi network. The mirror requires port 8765. Anyone with the link and network access can view the display and start or stop a test. This connection uses HTTP. Keep the link private and close the launcher after use.
5. Choose **Walk downstairs** at the PC or **Walk upstairs** at the router. Wait for the countdown, walk without looking at the screen and tap **At PC** or **At router** when you arrive. The destination records the direction, even if you selected the wrong starting button. Use **PC check** for a 90-second seated control.

### Check a route

The route preview shows four example landmarks. Choose your own on level ground and keep the same numbering between walks. The PC collects Wi-Fi readings with or without an open dashboard.

- **Start at 1** begins a separate timing test near the PC. Wait 15 seconds, then walk normally. Tap **Mark 2**, **Mark 3** and **Mark 4** as you pass your landmarks, or skip any mark you cannot make safely. Put the phone away before the stairs and tap **At router · Save** once safely beside the router.
- **Optional spot checks** let you test a single area with 8 seconds still, 8 seconds of movement and 4 seconds still. Use level ground with room to move.
- **Route map** and **Radar** show the same activity. The arrows preview a selected route. They do not locate anyone.

Turn reports use the time the PC receives each tap. The percentages measure how often consecutive fresh beacon readings changed. They are independent of the fraction of walks detected. Missing marks leave the adjacent segments unscored. These recordings are kept separate from guided walk statistics.

### Interpreting the radar

| Readout | What it measures |
| --- | --- |
| Main | A dip and recovery pattern compared with local reference walks |
| Adaptive | A second recovery rule that can accept a later rebound |
| Short activity | A brief signal change that may come from movement or interference |
| Gradual rise | A slower transition from quiet to sustained activity |
| Activity resumed | A short lull and renewed activity during the 25-second burst cooldown |
| Wi-Fi burst | A period of relatively quiet beacons, rapid changes and a slowdown |
| Signal estimate | An experimental direction guess based on changes in three four-second windows |
| Test history | Recorded direction labels, estimates, timings, sample counts and gaps |

Only the Wi-Fi burst detector increments the burst total. Short activity, gradual rises and resumed activity are provisional. The time beside gradual rises counts fresh readings outside tests in the current session. Saved events can span multiple sessions.

The selected direction drives the guided animation. The signal estimate is computed independently. Outside a test the radar may show a tentative direction or an unclear result. Replay results are kept separate from the live score. A zero counter does not establish that a room is empty.

## Chair and hand experiments

Run `python3 -B chair_capture.py` to record a seated and standing baseline. Start `./start.sh` without stair references, then open [the silent chair test](http://127.0.0.1:8765/chair). The optional GTK tools `chair_lab.py`, `chair_empty.py`, `chair_check.py` and `chair_solo.py` support additional calibration and testing. Use `hand_test.py` or `hand_test.py --paired` with Python for seated hand trials. The launcher can reuse matching profiles. Keep the chair, adapter and router fixed. Retrain after moving them.

Use `python3 -B vision.py --help` for explicit profile paths and CSI capture options. See [the signal processing notes](SIGNAL.md) for the room monitor, range checks, FeitCSI input and classifier validation.

## Tests and local recordings

```sh
python3 -B -m unittest discover -v
```

Tests use synthetic inputs and temporary files. After recording your own reference walks and guided trials, run `evaluate_recovery.py`, `evaluate_passage.py` and `evaluate_direction.py` with Python to compare the detectors offline. Keep development replays separate from new trials when judging performance.

The project stores local calibration files beside `app` and trial history in `history/`. These files may reveal activity times and link identifiers. Keep recordings, device diagnostics, CSV exports and mobile links private. The public source includes the collection and evaluation code. Each installation builds its own profiles.
