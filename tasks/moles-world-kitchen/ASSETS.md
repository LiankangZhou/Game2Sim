# Assets

Nothing is taken from the game: no model, picture, sound, name of a character, or text, and none of its artwork was rebuilt. The kitchen is our own design. What the table does not list is made by code in this folder: the plain shapes in `env/world.py` and `env/layout.py`, and the stoves, the pots, the prep tables, the fridge, the hood, the tools, and the partition in `env/look.py`.

| File or folder | What it is | Made by | Source | License | Changes |
|---|---|---|---|---|---|
| `env/tidybot` | The Stanford TidyBot, a base that drives in all directions, with a Kinova Gen3 arm and a Robotiq 2F-85 gripper | Jimmy Wu and others, Kinova, Robotiq, ROS-Industrial, Google DeepMind | [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), version 75baad4, folder `stanford_tidybot` | Base MIT, arm BSD-3-Clause, gripper BSD-2-Clause, see the three LICENSE files in the folder | Mesh files in one folder, by `pilot/pack_tidybot.py`. Other colors and gloss. The arm carries its own weight, and the drives of the base have limits of 300 N and 120 Nm, where the published file has none. Shapes, weights, joints, the drives of the arm and the gripper, and the friction of its pads are as published |
| `env/scenery` | Scans of surfaces and things of a kitchen, one line for each below, and our own surfaces `steel`, `iron`, `red_enamel`, `dark_enamel`, `fridge`, and `walnut` | Poly Haven, and ours | [polyhaven.com](https://polyhaven.com/license), and `pilot/make_surfaces.py` | CC0, and ours Apache-2.0 | Packed by `pilot/pack_scenery.py` |
| `downloads/` | Videos of this task, a win, a loss, and all 64 trials side by side, and the recordings of the 64 trials. No trial needs them | Made with `pilot/demo.py`, `pilot/wall.py`, and `env/record.py` | [Hugging Face, version v1](https://huggingface.co/datasets/Lucas12122002/moles-world-kitchen/tree/v1) | Apache-2.0 | None |

## The scans in `env/scenery`

All from Poly Haven under CC0. The file names begin with the name of the scan, and the sky is `sky.jpg`. Pictures are 1024 x 1024.

| Name | What it is | Made by |
|---|---|---|
| [beige_wall_001](https://polyhaven.com/a/beige_wall_001) | Surface: plaster | Dimitrios Savva, Rico Cilliers |
| [brown_floor_tiles](https://polyhaven.com/a/brown_floor_tiles) | Surface: floor tiles | Rob Tuytel |
| [dining_chair_02](https://polyhaven.com/a/dining_chair_02) | Model: chair | James Ray Cock |
| [food_apple_01](https://polyhaven.com/a/food_apple_01) | Model: apple | Oliver Harries |
| [hanging_industrial_lamp](https://polyhaven.com/a/hanging_industrial_lamp) | Model: lamp | Kuutti Siitonen |
| [jug_01](https://polyhaven.com/a/jug_01) | Model: jug | Kuutti Siitonen |
| [long_white_tiles](https://polyhaven.com/a/long_white_tiles) | Surface: wall tiles | Jenelle van Heerden, Sergej Majboroda |
| [oak_veneer_01](https://polyhaven.com/a/oak_veneer_01) | Surface: oak, also the start of our `walnut` | Jenelle van Heerden |
| [round_wooden_table_01](https://polyhaven.com/a/round_wooden_table_01) | Model: table | Ulan Cabanilla |
| [sweet_potato](https://polyhaven.com/a/sweet_potato) | Model: sweet potato | Jan Martens |
| [wall_clock](https://polyhaven.com/a/wall_clock) | Model: clock | PierreB3D |
| [warm_restaurant](https://polyhaven.com/a/warm_restaurant) | The light from outside | Greg Zaal, Jarod Guest |
| [wicker_basket_01](https://polyhaven.com/a/wicker_basket_01) | Model: basket | Kuutti Siitonen |
| [wood_table_001](https://polyhaven.com/a/wood_table_001) | Surface: table top | Dimitrios Savva, Rico Cilliers |
| [wooden_bowl_01](https://polyhaven.com/a/wooden_bowl_01) | Model: bowl | Oliver Harries |
| [wooden_cutting_board](https://polyhaven.com/a/wooden_cutting_board) | Model: cutting board | Kuutti Siitonen |
| [wooden_spoon](https://polyhaven.com/a/wooden_spoon) | Model: spoon | Ronnie Barter |
| [yellow_onion](https://polyhaven.com/a/yellow_onion) | Model: onion | Kuutti Siitonen |

**How to get them.** Nothing to download. Everything that a trial needs is in this folder. The videos and the recordings come with

```bash
hf download Lucas12122002/moles-world-kitchen --repo-type dataset --revision v1 --local-dir tasks/moles-world-kitchen/downloads
```
