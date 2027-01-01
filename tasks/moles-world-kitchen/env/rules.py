"""The rules of the kitchen. Events go in, the state of the round comes out.

Nothing here knows about a robot, a scene, or a simulator. RULES.md says where each number comes from.
A pot cooks for the cooking time of its dish once the button of its stove is pressed. Then it stays warm for some
time, and after that it is cold. Taking the pot off the stove stops the clock.
"""

SCALE = 4  # all cooking times of the game are divided by this
# name: (number in the game, number here, unit, where it comes from)
NUMBERS = {
    "bun": (30.0, 30.0 / SCALE, "s of cooking", "source: recipe table. Divided by 4"),
    "egg": (30.0, 30.0 / SCALE, "s of cooking", "source: recipe table. Divided by 4"),
    "roast": (120.0, 120.0 / SCALE, "s of cooking", "source: recipe table. Divided by 4"),
    "mushroom": (300.0, 300.0 / SCALE, "s of cooking", "source: recipe table. Divided by 4"),
    "keep_warm": (5, 5, "cooking times", "source: recipe table, the same in every row"),
    "warm_portions": (20, 20, "portions", "source: guide of June 2021"),
    "cold_portions": (15, 15, "portions", "source: guide of June 2021"),
    "opening_seconds": (None, 320.0, "s", "own choice: the game has no such clock. Too short to cook one pot at a time"),
}
DISHES = ("bun", "egg", "mushroom", "roast")
# rules that can be switched off for the second check, each with one line on what it does
RULES = {
    "cold_dish": "a dish that went cold gives fewer portions",
    "raw_dish": "a dish that was not cooked gives no portions",
    "opening_clock": "the round ends when the restaurant opens",
}


class Game:
    def __init__(self, dishes, off=()):
        """`dishes` names the dish in each pot."""
        unknown = set(off) - set(RULES)
        if unknown:
            raise ValueError(f"no such rule: {', '.join(sorted(unknown))}")
        self.off, self.dishes, n = set(off), list(dishes), len(dishes)
        self.number = {name: here for name, (_, here, _, _) in NUMBERS.items()}
        self.cook = [self.number[dish] for dish in dishes]
        self.start = [None] * n  # when the button was pressed
        self.taken = [None] * n  # what the pot was when it left the stove: raw, warm, or cold
        self.served = [None] * n  # what stands in the serving window: raw, warm, cold, or spoiled
        self.spoiled = set()  # pots that tipped over
        self.seconds, self.score = 0.0, 0
        self.target = n * self.number["warm_portions"]
        self.over = self.completed = self.timed_out = False
        self.events = []

    def tell(self, event, **facts):
        """Every event goes into the trace, with the score after it. A reviewer replays a trial from this."""
        self.events.append({"t": round(self.seconds, 3), "event": event, **facts, "score": self.score})

    def done(self):
        """The benchmark score: the share of the portions, out of 100."""
        return 100 * self.score / self.target

    # --- what a pot is now --------------------------------------------------
    def state(self, pot):
        if self.taken[pot]:
            return self.taken[pot]
        if self.start[pot] is None or self.seconds < self.ready_at(pot):
            return "raw"
        return "warm" if self.seconds < self.cold_at(pot) else "cold"

    def ready_at(self, pot):
        return self.start[pot] + self.cook[pot]

    def cold_at(self, pot):
        return self.start[pot] + (1 + self.number["keep_warm"]) * self.cook[pot]

    # --- what the detectors report --------------------------------------------
    def happen(self, event, pot):
        """The detectors call this."""
        if self.over:
            return
        facts = {"pot": pot, "dish": self.dishes[pot]}
        if event == "started":
            if self.start[pot] is not None or pot in self.spoiled:
                return
            self.start[pot] = self.seconds
        elif event == "taken":  # off the stove. The clock of the dish stops here
            if self.start[pot] is None or self.taken[pot]:
                return
            self.taken[pot] = facts["state"] = self.state(pot)
        elif event == "tipped":
            if pot in self.spoiled or self.served[pot]:
                return
            self.spoiled.add(pot)
        elif event == "served":
            if self.served[pot]:
                return  # it is handed over already
            self.served[pot] = what = "spoiled" if pot in self.spoiled else self.taken[pot] or "raw"
            full = what == "warm" or what == "cold" and "cold_dish" in self.off or what == "raw" and "raw_dish" in self.off
            self.score += self.number["warm_portions"] if full else self.number["cold_portions"] if what == "cold" else 0
            facts["state"] = what
            if what in ("raw", "spoiled"):
                event = f"served_{what}"
        self.tell(event, **facts)
        if all(self.served):
            self.over, self.completed = True, self.score >= self.target
            if self.completed:
                self.tell("all_served")
            else:
                cold = self.served.count("cold")
                why = [f"{cold} of {len(self.served)} dishes had gone cold on the stove"] * bool(cold)
                why += [f"{n} {word}" for word in ("raw", "spoiled") if (n := self.served.count(word))]
                self.tell("too_few_portions", why=", ".join(why))

    def tick(self, dt):
        """Call once per step."""
        if self.over:
            return
        self.seconds += dt
        if self.seconds >= self.number["opening_seconds"] and "opening_clock" not in self.off:
            self.over = self.timed_out = True
            self.tell("opened", why=f"the restaurant opened with {self.served.count(None)} pots not in the serving window")
