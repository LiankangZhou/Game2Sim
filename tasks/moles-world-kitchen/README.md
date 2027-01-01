# Six pots before opening, with the cooking rules of Mole's World

A robot has to cook six pots on three stoves before the restaurant opens, and carry each one to the serving window while it is still warm. Quick dishes go cold soon after they are done, slow dishes much later. With one pair of hands, the robot has to decide which pot cannot wait. All 120 portions mean that no dish went cold.

The kitchen, its look, and its layouts are our own design. From the game come only the rules of cooking and keeping warm, with their sources in [RULES.md](RULES.md).

## Task

- Task ID: `moles-world-kitchen`
- Proposal: [primorLee/Game2Sim#76](https://github.com/primorLee/Game2Sim/issues/76)
- Authors, three at most, and what each one did: Liankang Zhou (@LiankangZhou) chose the game and the scope, decided on the look, the robot, and the full round of six pots, and supervised the code and the experiments
- Others who helped: nobody
- Ability: Time pressure
- Decision being tested: carry the pot that goes cold first, or do what is nearest
- Length: 6 scored sub-goals (6 pots served) and 4 kinds of action (driving, grasping, placing, pressing)
- Changes to the rules of the game: see [RULES.md](RULES.md)

## Environment

- Simulator and version, hardware, dependencies: MuJoCo 4.2.0 with Python 3.11, on a CPU. [env/requirements.txt](env/requirements.txt) has the versions. Only pictures need a graphics driver, with OpenGL 4.5
- Robot: wheeled base, gripper, 1 in total. A Stanford TidyBot from [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie): a base that drives in all directions, a Kinova Gen3 arm, and a Robotiq 2F-85 gripper. Shapes, weights, joints, and the drives of the arm and the gripper are as published. A pot weighs 0.56 kg, and the gripper holds it by friction alone
- What the policy sees: the plans read the true state of everything. A model gets two pictures, one of the whole kitchen and one from the camera at the wrist, the clock, the portions, the screen of each stove, and where the robot itself is
- What the policy controls: the plans move the base (at most 0.6 m/s and 1.2 rad/s), the place and the angle of the gripper, and the fingers, 100 times a second. A formula gives the joints of the arm. A model uses tools such as `take`, `put`, and `press`
- Start and seeds: a seed chooses the dish in each of the 6 pots, which way round the kitchen is, and where the robot starts. **The 16 seeds of the table are chosen**: seeds 0 to 159 were played with both plans, the order of the pots decides who wins on 41 of them, and the table has the first 16 of these. Seeds 200 to 359 were used for building
- Your own policy: see [below](#play-it-with-your-own-policy)
- What is simplified: the base slides on joints with a force of at most 300 N, so its wheels do not roll and it cannot tip. The arm carries its own weight, as the real one does. Cooking is a clock, without heat, steam, or smell. The food is a solid part of the pot and cannot spill. Oven doors, fridge, and knobs do not move. Everything that the robot can reach has a contact shape, mostly boxes. The loose things on the tables and shelves have weight and can be pushed. The tables and chairs of the guests behind the partition are only drawn

## Run it

From the root of the repository, with Python 3.11:

```bash
pip install -r tasks/moles-world-kitchen/env/requirements.txt
python skills/game2sim/scripts/run_trials.py tasks/moles-world-kitchen --try nothing
python skills/game2sim/scripts/run_trials.py tasks/moles-world-kitchen --replay --seeds 3
python skills/game2sim/scripts/check_task.py tasks/moles-world-kitchen
```

The second command lets the robot stand still until the restaurant opens and ends with `not completed` and a score of 0. The third one plays four rounds again and compares them with the table. A round takes about 40 s of computing.

Every round leaves its whole state in `recordings/`, 20 times a second.

### Play it with your own policy

**A script.** Add a function to [policies/plans.py](policies/plans.py). It gets the running round as `world`, an object of the class `World` in [env/world.py](env/world.py). `world.lay` says where everything is, `world.game` keeps the rules, and skills such as `world.load(pot)` and `world.serve(pot)` in [env/skills.py](env/skills.py) move the robot. `run_trials.py tasks/moles-world-kitchen --try <its name> --seeds 3` plays it and leaves the table alone.

**A model.** Start the server in this folder. It needs a computer that can draw pictures:

```bash
python -m env.server --seed 3 --port 8770
```

Once it says `ready at http://127.0.0.1:8770`, let your model play from any other process:

```python
import json, urllib.request

def ask(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen("http://127.0.0.1:8770" + path, data) as answer:
        return json.load(answer)

told, tools = ask("/instructions")["instructions"], ask("/tools")
answer = ask("/call", {"name": "look", "arguments": {}})
while ask("/summary")["outcome"] == "running":
    name, arguments = your_model(told, tools, answer)
    answer = ask("/call", {"name": name, "arguments": arguments})
print(ask("/summary"))
```

`answer["pictures"]` holds `room`, the whole kitchen, and `wrist`, the view of the camera at the gripper, as PNG in base64. The model points at a place in a picture, and a tool goes there and acts:

| Tool | What it does |
|---|---|
| `look`, `wait` | Lets time pass, and takes new pictures |
| `drive_to` | Stands in front of a place |
| `take`, `put` | Lifts a pot by its handle, and sets it down |
| `press` | Pushes the button of a stove |
| `open_gripper` | Lets go |

A tool measures distances in the picture, as a depth camera does, and never reads a true position. It does not say whether it worked. The model has 100 calls. **The clock stands still while the model thinks**, so a result says how well it plans its time, not how fast it thinks.

To show that these tools are enough, a script that points at the right places with an error of up to 2 pixels won 16 of 16 rounds on seeds 200 to 215 through them, see [pilot/by_tools.py](pilot/by_tools.py). The script knows where to point, so this says nothing about the eyes of a model. No model has played yet. The first pictures take up to a minute, because the kitchen is built then.

## Results

<!-- results -->
| Condition | Plan | Completed | Timeouts | Mean time (s) | Mean score of the game | Mean benchmark score |
|---|---|---|---|---|---|---|
| Winning plan | `win` | 16/16 | 0 | 262.95 | 120 | 100 |
| Losing plan | `lose` | 0/16 | 0 | 256.89 | 113.44 | 94.53 |
| Losing plan, tested rule off | `lose` | 16/16 | 0 | 256.89 | 120 | 100 |
| Shortcut | `shortcut` | 0/16 | 0 | 129.87 | 0 | 0 |
<!-- /results -->

**The losing plan** does the same work with the same skills. It leaves the stove with the most urgent pot for later because something else is nearer, and one or more dishes go cold.

**With the rule `cold_dish` off**, its cold dishes count in full and it completes every round. So the cold dishes are what makes it lose.

**The shortcut** never uses a stove and gets no portions. With the rule `raw_dish` off, it completes the level, so this rule is what stops it.

- Videos: a win and a loss on seed 42, and all 64 trials side by side. They lie in `downloads/` as [win.mp4](downloads/win.mp4), [lose.mp4](downloads/lose.mp4), and [all-64-trials.mp4](downloads/all-64-trials.mp4), which git ignores, and are not uploaded yet
- What was checked in the original game, and what only in simulation: nothing was checked in the running game yet. The numbers of the rules come from the pages in [RULES.md](RULES.md). Everything else was checked in simulation
- Other layouts: on seeds 0 to 159 the winning plan completes 160 of 160 and the losing plan 119. On most layouts the nearest pot happens to be a good choice. [pilot/scan.csv](pilot/scan.csv) has all 320 rounds
- Checks that do not pass or do not apply, and why: none

## Work record

- Human hours: not written down yet
- What an AI assistant did, and who verified it: the design, the code, the tests, and these pages were written and the trials were run with an AI assistant (Claude), under the supervision of Liankang Zhou, who decides what is published
- Attempts that failed, and what fixed them: see [NOTES.md](NOTES.md#failed-and-why)
- Help from the core team: none
- Known limits: one kitchen with 3 stoves and 6 pots. Seeds chosen where the order decides, and some losses are narrow. One of the sources contradicts the rule of the cold dish. No comparison of the plans in the original game, no result of a model or a learned policy, and no real robot
