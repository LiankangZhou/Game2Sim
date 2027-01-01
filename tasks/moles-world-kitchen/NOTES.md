# Notes

For the next person or assistant who works on this folder.

## The brief

See [primorLee/Game2Sim#76](https://github.com/primorLee/Game2Sim/issues/76). It asks the maintainers about the cold dish, the opening clock, and the look. There is no answer yet.

## Measurements of the robot

From `python -m pilot.measure` in this folder, with one pot.

| Measure | Value | Compared with |
|---|---|---|
| Grip | 45 N a side, friction 0.6 | A pot of 0.56 kg, which is 5.5 N. Friction could hold 9.9 times as much |
| Grip width | 85 mm open | The grip of the handle is 28 mm wide where the fingers close |
| Arm | At most 93.4 Nm in the shoulder and 56.8 Nm in the elbow | Limits of 105 Nm in joints 1 to 4, and 52 Nm in joints 5 to 7 |
| Push | The base is held to 300 N and 120 Nm | It pushes nothing in this task |
| Reach | The hand works 0.48 to 0.58 m in front of the middle of the base, 0.82 to 1.07 m high | From the shoulder, at 0.62 m, to the wrist the arm reaches 0.735 m |
| Width of the robot | 0.48 m square, 69 kg | The aisle is 0.86 m wide between the stoves and the partition |
| Speed | 0.6 m/s, turns at 1.2 rad/s | The pots, stoves, and tables span 4 m |
| Time for one job | Taking a pot 10.8 s, setting it down 6.9 s, pressing 4.7 s, each with the drive to it | The quickest dish cooks for 7.5 s and stays warm for 37.5 s |

## Done

- Rules, detectors, layouts, plans, and a model without physics (`env/quick.py`), all without a simulator and with tests
- `env/quick.py` gives the same order and the same dishes as the simulator in 320 of 320 rounds, `python -m pilot.scan`
- The look, drawn over the plain shapes. It has no weight and no contact
- The tools and the server for a model. `python -m pilot.by_tools 200-215` wins 16 of 16 rounds
- Recordings of every trial, and the films from them: `python -m pilot.demo win 42` and `python -m pilot.wall`

## Open

- **The cold dish.** Two sources disagree, see [RULES.md](RULES.md#not-found-or-sources-disagree). An author who has played the game remembers it as the guide says, which is no measurement. A screenshot or a recording of the game would settle it
- The seeds of the table are the ones on which the order decides and one pot at a time is too slow. Ask the reviewer whether that is fine, or let the generator draw only such layouts
- The losses are narrow: on half of the 16 layouts the last cold dish is late by 2.1 s or less. Nothing in the trials is random, so they still repeat
- After a `put`, the arm often hides the stove in `room`, and `press` then refuses the point without losing time. Another point on the same stove works

## Failed, and why

- **Cooking one pot at a time won half of the table, by calculation.** A model that played through the server cooked its quick dishes one by one, and that showed it. The clock went from 400 to 320 s, and seeds on which it still works left the table. `pilot/scan.csv` was played at 400 s. The clock only ends a round, so `pilot/scan.py` reads the results for 320 s from it.
- **A copper lamp hid the light of the middle stove, and the numbers did not say that a pot stood on a stove before its button was pressed.** The same model said so. The lamps hang higher now, and the numbers have `pot`.
- **The losing plan won 157 of 160 rounds.** At the first time scale almost nothing went cold. All times are now divided by 4, chosen on seeds 200 to 359 with the model without physics.
- **The handle hit the palm of the gripper, and the pot leaned by 11 degrees.** The gripper now leans down by 10 degrees and holds the near end of the handle, 4 cm before its middle.
- **The onion and the sweet potato rolled up to 15 cm with nobody near.** They stood on their tips at the start. They lie on their side now, and `test_nothing_happens_while_nobody_acts` watches it.
- **The camera at the wrist saw nothing.** Its rays hit its own housing first. The tools skip the robot within 6 cm of a camera, as the picture does.
- **Rounds through the tools, 11 of 16.** A point 2 pixels beside the stove hit the robot, the button was not pressed, and the script never looked again. It now presses again when a stove stays dark, and wins 16 of 16.
- **The model without physics gave other winners than the simulator.** It started the dish when the button came up again, and not when it went down.
