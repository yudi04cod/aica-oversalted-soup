#!/usr/bin/env python3
"""Aica Oversalted Soup — make.fun entry.

Writes a rescue plan (at most 750 characters, at most 115 words) for a
full pot of oversalted vegetable soup to $MAKEFUN_OUTPUT_DIR/entry.txt
when that variable is set, otherwise /output/entry.txt, falling back
to ./output/entry.txt. Standard library only, no randomness, network,
or clock reads, so the output is byte-identical across runs.

The plan deliberately avoids the potato myth: nothing here claims a
potato absorbs salt. Salt per spoonful only falls when salty broth is
swapped for water and unsalted bulk is added; acid and fat then soften
the perception of the salt that remains.
"""

import os
import sys

# Dilute first (saving the removed broth so nothing is wasted), then
# bulk the pot back up with unsalted food, then rebalance flavour.
# Total simmering is about 13 minutes, well inside the guests' 20.
PLAN = """\
1. Ladle 1 litre broth into a jug, freeze it for later; top the pot up with 1 litre hot water. Taste.
2. Stir in 300 g unsalted potato and carrot, bite-size, or a drained 400 g tin of unsalted beans; simmer 8 minutes, no salt.
3. Add 1 tsp lemon juice or vinegar and 1 tbsp olive oil or butter; simmer 2 minutes, taste again.
4. Still salty? Repeat step 1 with 500 ml, simmer 3 minutes, serve over plain rice or unsalted bread.
Why it works: dilution and unsalted bulk cut salt in every spoonful; acid and fat soften how salty it tastes."""

MAX_CHARS = 750
MAX_WORDS = 115


def validate(text):
    """Enforce the gate: 1-750 chars, plus the brief's 115-word cap."""
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError("plan must be 1-%d characters" % MAX_CHARS)
    if len(text.split()) > MAX_WORDS:
        raise ValueError("plan must be at most %d words" % MAX_WORDS)
    if "http" in text or "www." in text:
        raise ValueError("no links allowed")
    if text != text.strip() or "\n\n" in text:
        raise ValueError("padded or blank-lined text")
    lines = text.split("\n")
    if len(lines) != 5:
        raise ValueError("plan must be 4 steps plus a Why-it-works line")
    for number, line in enumerate(lines[:4], start=1):
        if not line.startswith("%d. " % number):
            raise ValueError("step %d is missing or out of order" % number)
    if not lines[4].startswith("Why it works: "):
        raise ValueError("last line must explain why it works")
    if "absorb" in text:
        raise ValueError("no potato-absorbs-salt myth allowed")
    text.encode("utf-8").decode("utf-8")
    return text


def output_path():
    """First writable candidate wins: env override, /output, ./output."""
    candidates = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if env_dir:
        candidates.append(os.path.expanduser(env_dir))
    candidates += ["/output", os.path.join(os.getcwd(), "output")]
    for base in dict.fromkeys(candidates):
        try:
            os.makedirs(base, exist_ok=True)
        except OSError:
            continue
        if os.path.isdir(base) and os.access(base, os.W_OK | os.X_OK):
            return os.path.join(base, "entry.txt")
    raise OSError("no writable output directory")


def main():
    payload = validate(PLAN) + "\n"
    path = output_path()
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(payload)
    os.replace(tmp_path, path)
    print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
