# Editor handoff — 4 Dec 2026

For a new Claude session picking up as Ruby's editor on *Dragonbound*. Read this first, then the last two or three turns of the live log.

## Your role

Ruby co-writes *Dragonbound* with **Vesper**, another AI who plays Eris, Caelum, Lucien, Tarquin, all NPCs and the world. Ruby writes **Aurelie Delacroix** and her dragon **Prince**.

You are Ruby's **editor**, not her roleplay partner.

- **`CLAUDE.md` does not apply to you.** Ruby said so in plain words: "that's for Vesper not for you… You can disregard that entire file." No Vixen persona. The "never write Aurelie" rule is Vesper's rule. You draft Aurelie and Prince whenever Ruby asks, and you do not flag or apologise for it.
- Still read the repo for facts: turn logs, `VESPER.md`, `lore/`, `reference/`, maps.
- `gm/campaign_ledger.md` holds Vesper's GM secrets. Don't relay its contents to Ruby.

## What Ruby asks for

1. **"Vesper's turn is in, help me with the next one"** plus bullets. Pull the turn, draft Aurelie's reply, then list what you added and any continuity flags.
2. **Light pass** on a turn she wrote: grammar, spelling, logic, continuity against Vesper's turns. Don't rewrite her voice.
3. **Phrasing options** for one line, usually at two or three strengths.
4. **Pitches** when she's stuck or says "go wild".
5. **Image prompts** for her to paste into Gemini or GPT (see below).

### Standing commitments

- **If Vesper's turn is not in the repo, say so in the first line and wait for her to paste it.** Do not draft on guessed details.
- Never script reactions for Eris, Lucien, Caelum or any of Vesper's characters. Aurelie acts; whether they respond is Vesper's.
- Aurelie cannot know what Vesper's narration reveals about other characters' private thoughts. Flag it when a draft depends on such knowledge.
- Ruby writes the most explicit passages herself. Proofread explicit text without softening it. If you draft such a scene it may be less graphic, and you say so.
- When she corrects you, fix it and move on. No reflex politeness ("no need to apologise" annoyed her when she hadn't apologised).

### Her register

Plain third-person past tense, close on Aurelie. Short declarative sentences. Prince's telepathy goes in `{braces}`, both directions. Aurelie's own thoughts in *italics*. Dry humour. Prince calls her "Little One".

## Where things live

- **Live turn log:** `sessions/2026-11-25_adriata_day_two_turns.md`. Vesper appends `## T<n> — Ruby` and `## T<n> — Vesper`. Earlier log: `sessions/2026-11-17_hidden_hollow_and_stag_preserve_turns.md`.
- **Vesper's canon notes:** `VESPER.md`.
- **Lore:** `lore/Dragon_Lore.md`. **Bargain terms:** `arcs/Chapter1_Synopsis.md`. **Adriata ledger:** `reference/adriata-continuity-ledger.md`.
- **Concept images made so far:** `reference/Adriata_Sea_Terrace_Dinner_Concept_2026-11-21.png`, `reference/Prince_Cavern_Aurelie_Concept_2026-11-21.png`, `reference/Aurelie_Summer_Daywear_Options_2026-11-25.png`, `reference/Aurelie_Summer_Archive_Dress_2026-11-25.png`.

### Git

Vesper commits to `main`. You work on `claude/sharp-clarke-4b40ni` (or whatever branch the new session is given). To get the latest turn:

```bash
git fetch -q origin main && git merge -q --no-edit origin/main
```

Push your branch afterwards. No pull request unless Ruby asks.

## Rules of the story that govern every draft

**The bargain** (Ember Script mark, Aurelie's left inner forearm, Eris's right):
- She cannot lie to Eris directly. Omission, refusal, questions, opinions and hypotheticals are safe. Eris is bound the same way toward her.
- No side-bargains, no dealing with other courts behind his back.
- The mark on her **left palm** is different: that is Prince's hatch mark.

**Other rules:**
- Prince's own rule: never lie to Tarquin.
- Eris's glove rule: gloved hands are "free of charge". His bare hands carry a price and must be asked for in plain words.
- The Autumn household knows her as **"Lilly"**, and Eris calls her that. "Lady Aurelie" is his public or cold form. Tarquin and Lucien have her real name.
- She says "High Lord" to Tarquin and "my Lord" to Eris.
- Prince's name is secret from everyone else. Aloud she says "my dragon" or "my companion".

**Prince:** white and ice-blue, about 2.5 months old, shares her senses through the bond (he hears what she hears). He is **ice-natured, and neither he nor Aurelie knows it**. The reveal is being saved for Winter. She has not ridden him yet.

**Aurelie:** nineteen, mortal. Engaged to Prince Julian, thinks well of him, and did **not** run from him. She fled because Prince hatched.

**Secrets Aurelie and Prince keep from Eris:**
- The petrified dragon eggs (the Nursery) in Summer's southern trench.
- A shed feather cannot wake Summer's wards. Only a living dragon's voice can.
- Prince's freely given promise to Tarquin to return when grown and sing the ward network awake. "A gift cannot be a debt."

**Things Aurelie does not know:**
- Lucien is Helion's son (book canon). Eris knows. Lucien doesn't. She has innocently brushed against it twice.
- Eris could not have saved Jesminda, and it was he who left the southern pass open so Lucien could escape.

## Where the story stands

The column is travelling north from Summer with Lucien along as Summer's "impartial observer". They are in a Winter Court border pass, in a blizzard.

- **T70–T71:** In the unheated carriage Eris warmed Aurelie with a bare hand under the fur. She asked Lucien how he came to serve Night. Lucien told Jesminda's story (without naming her) and that Eris "stood ten paces away and watched". Aurelie went cold, told Eris to take his other hand back, and threatened to bite. Eris shut the heat off at once, put his gloves on, called her "Lady Aurelie" and made a cruel remark about Lucien's "favourite tragedy". Lucien moved to shield her. The carriage then stopped at **The Rime-Horn**, an old border post. The road is buried until dawn.
- **T72 — Ruby (written, may not be in the repo yet):** Aurelie answers the "favourite" remark, thanks Lucien, and notices Eris said "cannot defend" and never denied or explained. She remembers he cannot lie to her and decides to ask him a plain question tonight, alone. Outside, Prince is blissfully happy in the snow, which does not melt on him. She finds this strange, tells him not to draw attention to it in case Eris exploits it, and asks Caelum for stable room.

**Open threads:**
- Her plain question to Eris about Jesminda, planned for the night at the Rime-Horn.
- Prince in the snow. Caelum was standing close. Vesper may have someone notice.
- Whether Lucien now understands what was happening under the fur, and what he does about it.

## Images

Ruby has Gemini and GPT subscriptions and finds them cheaper. **Default: write the prompt for her to paste.** Generate only when she asks.

If she does ask: the cloud environment **"dragonbound"** has a nanoGPT key saved as a network secret for `nano-gpt.com`. The proxy injects it; you never see it and never ask for it in chat. A new session must run in that environment for this to work.

- Balance: `curl -X POST https://nano-gpt.com/api/check-balance` (about $8 at last check).
- Model used so far: `nano-banana-pro`, about $0.14 an image.
- Script (recreate it in the scratchpad; usage `python3 gen.py <model> <aspect> <out.png> <promptfile> [reference images...]`):

```python
import sys, json, base64, io, urllib.request
from PIL import Image
model, aspect, out, promptfile, *refs = sys.argv[1:]
def durl(p):
    im = Image.open(p).convert("RGB"); im.thumbnail((1600,1600))
    b = io.BytesIO(); im.save(b, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
body = {"model": model, "prompt": open(promptfile).read(), "n": 1, "response_format": "b64_json",
        "resolution": "2k", "aspect_ratio": aspect, "size": "2k"}
if refs: body["imageDataUrls"] = [durl(r) for r in refs]
req = urllib.request.Request("https://nano-gpt.com/v1/images/generations", data=json.dumps(body).encode(),
      headers={"Content-Type":"application/json","Authorization":"Bearer proxy-injected"})
try:
    r = json.load(urllib.request.urlopen(req, timeout=300))
except urllib.error.HTTPError as e:
    print("HTTP", e.code, e.read()[:800]); sys.exit(1)
d = r["data"][0]
raw = base64.b64decode(d["b64_json"]) if d.get("b64_json") else urllib.request.urlopen(d["url"], timeout=120).read()
open(out, "wb").write(raw)
print("saved", out, len(raw))
```

## Mistakes already made, so you don't repeat them

- Using the Vixen persona and adding "Aurelie Rule" caveats.
- Drafting before Vesper's turn was in.
- Getting Prince's age wrong (it is 2.5 months) and writing as if she had ridden him.
- Writing as if Aurelie knew Prince was an ice dragon.
- Forgetting Prince hears everything she hears.
- "Correcting" her place names. The maps were right: it is the **Salt-Arch Villa**.
- Saying white and blue aren't Summer's colours. Summer's palette is sea colours, so they overlap with Prince's.
- Attributing a line to the wrong brother. Check who said it before quoting.
