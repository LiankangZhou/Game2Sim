## Task

- **Game, with its catalog ID:** Mole's World (mobile, 2021), `moles-world`. Task ID: `moles-world-kitchen`
- **The one part:** the cooking before the restaurant opens. One robot runs 3 stoves and 6 pots in two batches of 3. It sets each pot on a stove, starts it, and carries the finished pot to the serving window.
- **Main ability:** time pressure
- **The decision a level tells apart:** with pots done on the stoves and others still waiting, save the pot that goes cold first, or do what is nearest to the robot.
- **What makes it hard:** a dish stays warm for five times its cooking time, so a quick dish goes cold soon and a slow dish much later. The nearest pot is often not the urgent one, and every carry costs a drive across the kitchen and a turn to the window. The other cooking proposals (#66, #47, #35) tell apart working side by side from working one order at a time. Here both plans use all three stoves at once and differ only in what they do next: save a cooling pot, or start a new one. Left out: customers and selling, ingredients and recipe research, the fridge, private dishes, hired Lahms, and restaurant upgrades.
- **Success, failure, timeout:** success when the portions in the serving window reach the target at the end of the opening clock. Failure with fewer portions. Timeout when the clock ends with a pot still not delivered.
- **Length and seeds:** about 4 to 5 minutes of simulated time, on an opening clock of 400 s. The seed chooses the dish in each pot, and so its cooking and keep-warm time, which way round the kitchen is, and where the robot starts. 16 seeds for the table, others for building.
- **Sub-goals and kinds of action:** 6 scored sub-goals (6 pots in the window while warm) and 4 kinds of action (driving, grasping, placing, pressing the stove button).

## Rules and robot

- **Every dish has a cooking time and a keep-warm time, after which it goes cold:** [recipe table, TapTap](https://www.taptap.cn/moment/149942074131613917). The keep-warm time is five times the cooking time in every row we read: 30 s and 2 min 30 s, 2 min and 10 min, 5 min and 25 min, 30 min and 2 h 30 min. Here all times are divided by 4, so that a dish can go cold on a small kitchen. The ratio of five stays.
- **A cold dish is not lost but gives fewer portions, 15 in place of 20:** [guide of June 2021, 9game](https://www.9game.cn/moerzhuangyuan1/5194688.html). Here a warm pot scores 20 portions and a cold pot 15. The same guide tells the player to take dishes out before they go cold, so here the keep-warm clock stops when the pot leaves the stove.
- **Stoves are bought, and a restaurant has several:** [player's post, Xiaomi game center](https://game.xiaomi.com/viewpoint/1371344542_1624527089420_13). Here there are 3, and each keeps its own clock.
- **The player starts business when they choose, and business lasts 2 hours a day:** [player's post, Xiaomi game center](https://game.xiaomi.com/viewpoint/1359077112_1636543778404_13). Here an opening clock of 400 s ends the level, as in the catalog's part. Without it the robot could cook one pot at a time and no pot would ever go cold.
- **Robot:** one Stanford TidyBot, a robot that exists: a base that drives in all directions, a Kinova Gen3 arm, and a Robotiq 2F-85 gripper. It is the published model from MuJoCo Menagerie, with its own cameras at the base and the wrist. Shapes, weights, joints, and the drives of the arm and the gripper are unchanged. The base moves on planar joints, here with a limit of 300 N and 0.6 m/s. The wheels do not roll.
- **Pots:** the gripper holds a pot by the grip of its handle, by friction alone. The robot sets the pot on the stove and presses the start button with closed fingers. A pot counts once it stands still and upright on the shelf of the window with the gripper open. A pot that tips over scores nothing. The food is a solid part of the pot. No fluid is simulated.
- **Simulator:** MuJoCo 4.2.0 on a CPU. The computer is a Windows 11 laptop with an RTX 4080

## Test plan

- **Winning plan:** when a finished pot goes cold within 40 s, carry the one that goes cold first. Otherwise set the next pot on a free stove.
- **Losing plan:** the same work with the same skills, but always do what is nearest to the robot, be it a finished pot or a new one. The rule to switch off is the cold dish: with it off, a cold pot scores 20.
- **Shortcut:** carry the pots from the prep tables straight to the window and never cook them. `served_raw` will be in `prohibited_events`.
- **Assets:** a realistic restaurant kitchen. Floor tiles, plaster, wall tiles, wood, the dining tables and chairs, the pendant lamps, the food, and the small things on the tables are scans from Poly Haven (CC0). The stoves, the pots, the prep tables, the fridge, the hood, and the partition with the serving window are our own design, made by code, under Apache-2.0. The TidyBot is from MuJoCo Menagerie: the base under MIT, the arm under BSD-3-Clause, and the gripper under BSD-2-Clause. Only the arrangement follows a restaurant kitchen of the game: single stoves in a row at the back wall, prep tables beside them, the fridge in the corner, and a partition of posts and glass with the serving window, behind which the guests sit. Nothing is taken from the game, and its artwork is not copied.

**Already tried.** The full round: 3 stoves, 6 pots, two batches, all 6 sub-goals. Nothing is attached to the gripper, and the plans read the true state.

The time scale was chosen on seeds 200 to 359. Then seeds 0 to 159 were scanned with both plans. The winning plan completes all 160, the losing plan 119. So the order decides on 41 of them, and the first 16 of those are in the table:

| Plan | Completed | Portions | Last pot in the window |
|---|---|---|---|
| Winning | 16/16 | 120 of 120 | 238 to 302 s |
| Losing | 0/16 | 100 to 115 of 120, one to four pots cold | 236 to 299 s |
| Losing, cold dish off | 16/16 | 120 of 120 | 236 to 299 s |
| Shortcut | 0/16 | 0 of 120, no pot cooked | 127 to 132 s |
| Nothing | 0/16 | 0, timed out | none |

The winning plan takes every pot at least 13.3 s before it goes cold. The losing plan takes its latest pot 1.2 to 23.9 s too late, 3.1 s in the middle. In all 368 trials the robot touched nothing but pot handles and buttons, and no pot was dropped or tipped. Everything the robot can reach has a contact shape. The loose things on the prep tables and the shelves have weight and can be pushed, and a touch on any of them would count as a collision. The gripper holds a pot of 0.56 kg with 45 N on each side, about ten times what friction needs.

**Open problems**

1. Two sources disagree on the cold dish. The guide of June 2021 gives numbers, 15 in place of 20. A [player's post of the same summer](https://game.xiaomi.com/viewpoint/1371344542_1624527089420_13) says a cold dish loses nothing. We use the guide.
2. The opening clock is not a rule of the game. We add it to match the catalog's part.
3. No source says whether the keep-warm time starts when cooking starts or when it ends. We start it when cooking ends.
4. Some losses are narrow: on half of the 16 layouts the losing plan is at most 3.1 s late.

## Team

- **GitHub names, and who does what:** @LiankangZhou: chose the game and the scope, and will check the source rules and the evidence before the pull request. Claude, an AI assistant, drafted the design, wrote and ran the code, and drafted this text.
- **Videos:** two videos are below, one win and one loss, both on seed 42
- **Help we need:** please tell us whether the cold-dish rule of 2021 and the opening clock are acceptable, and whether the look is close enough to a real kitchen, so that the rest can be done in the same way.

## Videos

Four times as fast as the trial. Nothing is cut out.

**Win, seed 42**

https://github.com/user-attachments/assets/9209cb61-b55b-48b5-8ba4-804932258b40

**Loss, seed 42**

https://github.com/user-attachments/assets/89aae278-79db-4308-8277-bc7d9edda7b8

## Pictures

The kitchen, a stove with a pot, the serving window from where the guests sit, and the camera at the wrist.

<img width="1600" height="900" alt="look-room" src="https://github.com/user-attachments/assets/c1d4b2d2-c277-477f-87d1-3589e84f1267" />

<img width="1600" height="900" alt="look-stove" src="https://github.com/user-attachments/assets/c65a94ed-c980-440a-b8c8-5a59b1b05918" />

<img width="1600" height="900" alt="look-window" src="https://github.com/user-attachments/assets/f1b1f2dd-0611-4009-adb6-35c6b7bd4c89" />

<img width="1600" height="900" alt="look-wrist" src="https://github.com/user-attachments/assets/26438d62-8bf0-4a90-af3a-dcc1691642ff" />