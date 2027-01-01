# Rules of Mole's World, moles-world-kitchen

The player runs a restaurant. They put dishes on several stoves and have to take each one off after it is done and before it goes cold. Quick dishes go cold soon, slow dishes much later, and a player who takes the next best pot loses the quick ones. Here a round ends when all six dishes are handed over, or when the restaurant opens.

Only these rules come from the game. The kitchen, its furniture, the pots, and everything on the screen are our own design.

The pages in the table were read in December 2026. They are Chinese. Nothing was checked in the running game for this task.

## Rules

| Rule | When this happens | This changes | Number in the game | Source | Number here | Why it differs |
|---|---|---|---|---|---|---|
| `bun`, `egg`, `roast`, `mushroom` | A pot stands on a stove, and the button of this stove is pressed | The dish is done after its cooking time | 30 s, 30 s, 120 s, 300 s | **source**: [recipe table, TapTap](https://www.taptap.cn/moment/149942074131613917) | 7.5 s, 7.5 s, 30 s, 75 s | **measured**: all times are divided by 4. At the original times no dish goes cold while one robot works in a small kitchen. Scales from 2.5 to 5 were compared on seeds 200 to 359, which are not in the table |
| `keep_warm`, tested as `cold_dish` | A dish is done and still on the stove | It goes cold after this time | 5 times the cooking time, in every row we read, such as 30 s and 2 min 30 s | **source**: [recipe table, TapTap](https://www.taptap.cn/moment/149942074131613917) | 5 times | |
| The clock stops off the stove | The pot is 2 cm above the stove, or 5 cm beside its middle | The dish stays as it is | Players are told to take dishes out before they go cold | **source**: [guide of June 2021, 9game](https://www.9game.cn/moerzhuangyuan1/5194688.html) | the same | |
| `warm_portions` | A warm pot stands in the serving window, upright, at rest, and let go of, for 0.5 s | The portions go up | 20 | **source**: [the same guide](https://www.9game.cn/moerzhuangyuan1/5194688.html) | 20 | |
| `cold_portions`, tested as `cold_dish` | The same with a cold pot | The portions go up by less | 15 | **source**: [the same guide](https://www.9game.cn/moerzhuangyuan1/5194688.html). Sources disagree, see below | 15 | |
| `raw_dish` | The same with a pot that was not cooked, or left the stove too early | Nothing | A dish has to be cooked before it is sold | **own choice** of the number: no source names one | 0 | The robot could otherwise skip the stoves |
| `opening_clock` | The clock reaches the opening | The round ends | The player opens when they like, and is open for 2 hours a day, [player's post](https://game.xiaomi.com/viewpoint/1359077112_1636543778404_13) | **own choice** | 320 s | Without an end, a robot could cook one pot at a time, and nothing would ever go cold. At 400 s, our first choice, this still won half of the table by calculation. At 320 s it wins no seed of the table, and the winning plan still has time to spare |

## Kept, changed, left out

| Mechanic of the game | Kept, changed, or left out | Reason |
|---|---|---|
| Cooking time, keep-warm time, cold dishes | Kept, all times shorter by the same factor | They are the part |
| Several stoves, each with its own clock, [player's post](https://game.xiaomi.com/viewpoint/1371344542_1624527089420_13) | Kept: 3 stoves | Enough that one dish goes cold while the robot works on another |
| Starting a stove with a tap | Changed: the robot sets a pot on the stove and presses a button | What the player does with a tap, the robot does by hand |
| Taking a dish out with a tap | Changed: the robot lifts the pot by its handle and carries it to the serving window | The same |
| Opening the restaurant | Changed: a clock | See `opening_clock` |
| Choosing recipes, ingredients, recipe research | Left out: the pots are filled, and the seed chooses the dishes | The part begins when the pots are ready |
| Guests, selling, helpers, upgrades, friends | Left out | Not in this part |

## Scoring, start, and end

- Score of the game: portions, 120 at most
- Benchmark score: the share of these portions, from 0 to 100
- Start of a level: six filled pots on two prep tables, three empty stoves, an empty serving window, and the robot in the aisle. The seed chooses the dish in each pot, which way round the kitchen is, and where the robot starts
- The level is completed when: all six pots stand in the window with 120 portions, so every dish was warm
- The level is lost when: all six pots stand in the window with fewer portions
- Time limit, and whether the game has it or you added it: 320 s, which we added. The level is then lost, and `timed_out` is set

## Other characters

None.

## What the player cannot do

- `served_raw`: hand over a dish that was not cooked
- `served_spoiled`: hand over a pot that tipped over

## Plans

The table counts only rounds that were played in the game to compare these plans, and there is none.

| Plan | What it does | Result in the game | Rounds played |
|---|---|---|---|
| Winning | Carries the pot that goes cold first, when one goes cold within 40 s. Otherwise it sets the next pot on a free stove | not compared | 0 |
| Losing | The same work with the same skills, but always does what is nearest, be it a finished pot or a new one | not compared | 0 |
| Shortcut | Carries the pots straight to the window and never uses a stove | impossible | 0 |

## Not found, or sources disagree

- The guide of June 2021 says that a cold dish gives 15 portions in place of 20. A [player's post of the same summer](https://game.xiaomi.com/viewpoint/1371344542_1624527089420_13) says that it loses nothing. We use the guide. Liankang Zhou has played the game and remembers it as the guide says. This is experience and no measurement, and there is no screenshot. With the post, the rule that decides this level would not exist.
- No source says whether the keep-warm time starts when cooking starts or when it ends. We start it when cooking ends.
- No source says what the screen of a stove shows. Here it shows the dish and the seconds since the button was pressed.
