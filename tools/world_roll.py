#!/usr/bin/env python3
"""world_roll.py: the Dragonbound "anything could happen" die.

Ruby, 9 Dec 2026 13:52: "I want the world to feel alive... anything could
happen." This keeps the world from waiting on my mood. Roll at every scene
change (new place, new morning, a time skip) and play what comes up straight.
She can still steer OOC or correct a beat before it goes into the ledger.

Usage:
  python3 tools/world_roll.py                # one roll for a scene change
  python3 tools/world_roll.py --n 3          # three beats (a travel day)
  python3 tools/world_roll.py --seed 77      # reproducible roll
  python3 tools/world_roll.py --clocks 1:1/4,2:0/6,3:2/8,4:2/6,5:1/6

The die (d6):
  1-2  quiet: the world goes on without them; give one line of texture
  3-4  texture: an unbidden thing (weather, beasts, people, custom, mercy)
  5    complication: something costs time, comfort, cover or trust
  6    clock omen: the threat clocks show their teeth; a fuller clock is likelier

Rules carried from arcs/Threat_Clocks_2026-12-08.md: hit the world before her
agency. Never write Aurelie's reactions or Prince's choices. Prince is never
hurt, caught or outwitted without Ruby. Mercies are real too, because a world
that only bites is as fake as one that never does.
"""
import argparse
import random

TEXTURE = {
    "weather & land": [
        "A whiteout rolls down off the peaks inside a quarter-hour; flying is out until it lifts.",
        "Clear, brutal cold. Breath freezes in beards; anything wet is ice by noon.",
        "The aurora comes out in daylight here, faint green over the snowfields. Locals don't look up at it.",
        "A frozen lake to cross: blue-black ice, singing and cracking under weight.",
        "Avalanche thunder far off. A whole slope they'd planned to use is now a white fan of debris.",
        "Warm wind (a foehn) out of nowhere. Snow-melt, slush, and every track they leave is suddenly deep.",
    ],
    "beasts": [
        "Snow-hares by the hundred, bolting the same way. Something upslope is moving them.",
        "A white stag watches from the treeline and doesn't run from the dragon. That's wrong.",
        "Ice-wolves tail them at a distance for a day. They're curious, not hungry. Not yet.",
        "A dead frost-wyrmling under the snow, centuries old. Prince's kind? Close enough to hurt.",
        "Ravens follow the coach. Ordinary ravens, maybe.",
        "A foxhound goes rigid and refuses a path. Caelum's ears go back a breath later.",
    ],
    "people": [
        "A peddler with a sled of needles, salt and gossip. He'll trade news for news.",
        "A Winter child dares herself to touch the dragon's tail and runs off shrieking with joy.",
        "A pilgrim party bound for a frozen shrine wants to share their fire, and their prayers.",
        "A deserter from a Winter garrison, half-frozen, who knows the sentry rotations.",
        "An old human trapper living in the Wall's shadow, who hasn't seen fae up close in forty years.",
        "Two Winter lovers eloping south the other way, terrified of being recognised.",
    ],
    "winter custom": [
        "Longest-night preparations: every window in the village gets a lit candle, and strangers are owed bread.",
        "A guest-right ritual: salt on the tongue at the door. Refuse it and the house turns cold.",
        "Ice-carvers at work on a hall of statues for a feast; one of them is carving a dragon from rumour.",
        "A bone-flute funeral on the frozen river, the body set under the ice to keep till spring.",
        "Winter courtesy: you don't say your full name under an open sky. Someone just did.",
    ],
    "mercy": [
        "A post-house keeper's wife slips Aurelie wool stockings and says nothing about it.",
        "A hot spring steaming in a rock cleft, big enough for a dragon to lie half in.",
        "A good, dry cave with old Autumn sigils in it: someone from home sheltered here once.",
        "Tomas finds a letter-carrier who will take a message south, no questions asked.",
        "A quiet night. Truly quiet. Nothing ticks.",
    ],
}

COMPLICATION = [
    "A coach axle cracks on the ice; a day lost, or the coach left behind.",
    "One of the horses goes lame. Someone has to decide what to do with it.",
    "Supplies run short: the cold eats food twice as fast as planned.",
    "Caelum and Eris clash over the route, in front of everyone.",
    "Someone falls ill: Tomas, a fever from the cold. He hides it as long as he can.",
    "The map is wrong. The pass Eris remembered from a century ago is gone.",
    "A bridge is out, and the long way round goes past a garrison.",
    "A debt comes due: someone along the road recognises a Vanserra and wants payment for an old wrong.",
]

OMENS = {
    1: ["Fresh boot-prints circle the camp at night; Winter scouts, three or four.",
        "A signal fire is lit on a ridge behind them, then another further on.",
        "A crossbow bolt of blue ice, stuck in a tree at head height. A warning, or a miss."],
    2: ["A stranger asks one question too many about 'the girl's' health.",
        "The innkeeper insists Aurelie takes the room at the back, the one with one door.",
        "A cup at supper smells faintly of something it shouldn't."],
    3: ["A foreign coin in the change at a market, sea-salt still in its stamp.",
        "A rumour on the road: a continental ship put in early and paid in gold.",
        "Someone has been asking after 'a dark-haired girl from Hightower.'"],
    4: ["An Autumn courier's horse, riderless, saddle still warm.",
        "Eris smells his brother's magic on a burned-out waystation.",
        "A reward notice with Aurelie's name spelled correctly. That's how they know it's real."],
    5: ["Shadows in a room that don't match the lamps.",
        "Lucien goes quiet mid-sentence and looks at a corner of the ceiling.",
        "A Night Court raven-feather left on the coach seat. Courteous, and meant to be noticed."],
}


def parse_clocks(s):
    fill = {}
    for part in s.split(","):
        k, v = part.split(":")
        have, total = v.split("/")
        fill[int(k)] = int(have) / int(total)
    return fill


def roll_once(rng, fill):
    d = rng.randint(1, 6)
    if d <= 2:
        cat = rng.choice(list(TEXTURE))
        return d, "quiet", f"(one line of background) {rng.choice(TEXTURE[cat])}"
    if d <= 4:
        cat = rng.choice(list(TEXTURE))
        return d, f"texture: {cat}", rng.choice(TEXTURE[cat])
    if d == 5:
        return d, "complication", rng.choice(COMPLICATION)
    clocks = list(OMENS)
    weights = [0.25 + fill.get(c, 0) for c in clocks]  # fuller clocks bite more often
    c = rng.choices(clocks, weights=weights)[0]
    return d, f"CLOCK {c} OMEN (tick it +1 in the ledger)", rng.choice(OMENS[c])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, default=1)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--clocks", default="1:1/4,2:0/6,3:2/8,4:2/6,5:1/6")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    fill = parse_clocks(a.clocks)
    for i in range(a.n):
        d, kind, text = roll_once(rng, fill)
        print(f"[{i+1}] d6={d} · {kind}\n    {text}")


if __name__ == "__main__":
    main()
