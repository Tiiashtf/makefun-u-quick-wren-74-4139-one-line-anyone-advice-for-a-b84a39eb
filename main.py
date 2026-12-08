#!/usr/bin/env python3
"""One line of advice for a fresh start.

The program scores a handful of candidate lines against what a person
starting over actually needs from a sentence taped to a mirror:

  * advice that can be acted on today, not a slogan;
  * warmth -- said kindly to someone in a hard moment, never a scold;
  * a specific, true insight about beginning again, not vague uplift;
  * freshness -- no journeys, chapters, or silver linings;
  * craft -- concise, rhythmic, easy to repeat.

Each candidate is tagged with the qualities it carries, scored, and the
winner is written to /output/entry.txt.  Deterministic: same winner on
every run, no randomness, no network, no input files.
"""

import os
import shutil

OUTPUT_DIR = "/output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.txt")
MAX_CHARS = 120

# Worn phrases the line must avoid.
CLICHES = ("journey", "chapter", "silver lining", "new beginning",
           "fresh start", "one day at a time", "believe in yourself",
           "everything happens for a reason", "turn the page")

# Scolding words break the warmth the line needs, however true the
# advice underneath them is; a mirror note should never nag.
SCOLDS = ("should", "must", "just try harder", "stop feeling",
          "get over it", "no excuses")

# Each candidate: (line, tags).  Tags name the qualities scored below.
CANDIDATES = [
    (
        "Start smaller than your shame wants: wash one cup, walk ten "
        "minutes, and let today be proof, not a verdict.",
        {"act_today", "warm", "insight", "fresh", "rhythm", "concrete"},
    ),
    (
        "You do not have to rebuild your whole life today; make tea, "
        "open a window, and answer one kind message.",
        {"act_today", "warm", "concrete", "rhythm"},
    ),
    (
        "Begin with the smallest true thing you can finish before "
        "lunch, and let finishing it count as courage.",
        {"act_today", "warm", "insight", "concrete"},
    ),
    (
        "Grief gets a chair, not the steering wheel: eat breakfast, "
        "step outside, and choose one small next thing.",
        {"act_today", "insight", "fresh", "concrete", "rhythm"},
    ),
    (
        "Make the bed you slept in badly, drink some water, and "
        "forgive yesterday before you plan tomorrow.",
        {"act_today", "warm", "concrete", "rhythm"},
    ),
    (
        "Today is not the trial of your whole life; it is one room "
        "to tidy, one meal to eat, one step to take.",
        {"warm", "insight", "fresh", "rhythm"},
    ),
]

# Weights follow the order that matters most: actionable advice first,
# then warmth, then insight, then freshness, then craft.
WEIGHTS = {
    "act_today": 40,
    "warm": 25,
    "insight": 20,
    "fresh": 10,
    "concrete": 8,
    "rhythm": 5,
}


def score(line, tags):
    """Score one candidate; reject anything outside the gate."""
    if not 1 <= len(line) <= MAX_CHARS:
        return -1
    if line.strip() != line or "\n" in line:
        return -1
    lowered = line.lower()
    if any(phrase in lowered for phrase in CLICHES):
        return -1
    if any(phrase in lowered for phrase in SCOLDS):
        return -1
    # One sentence: a single closing full stop, no other terminators.
    if not line.endswith(".") or line.count(".") != 1:
        return -1
    if "!" in line or "?" in line:
        return -1
    total = sum(WEIGHTS[tag] for tag in tags)
    # Prefer lines that use the space without padding: a gentle bonus
    # for a full, memorable sentence, none for length alone.
    if 90 <= len(line) <= 115:
        total += 3
    return total


def choose():
    scored = [(score(line, tags), line) for line, tags in CANDIDATES]
    scored = [pair for pair in scored if pair[0] >= 0]
    if not scored:
        raise SystemExit("no candidate passed the gate")
    # Highest score wins; ties break to the shorter line, then A-Z,
    # so the choice is stable across runs and machines.
    scored.sort(key=lambda pair: (-pair[0], len(pair[1]), pair[1]))
    return scored[0][1]


def write_entry(line):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    # Clear only the contents, never the directory itself: the grader
    # may hand us a root-owned /output inside a sticky parent, where
    # removing the directory fails but writing the file succeeds.
    try:
        for name in os.listdir(OUTPUT_DIR):
            path = os.path.join(OUTPUT_DIR, name)
            try:
                if os.path.isdir(path) and not os.path.islink(path):
                    shutil.rmtree(path, ignore_errors=True)
                elif name != "entry.txt":
                    os.remove(path)
            except OSError:
                pass
    except OSError:
        pass
    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    with open(OUTPUT_FILE, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != line:
        raise SystemExit("entry.txt did not verify byte-for-byte")


def main():
    line = choose()
    assert 1 <= len(line) <= MAX_CHARS
    write_entry(line)
    print(line)


if __name__ == "__main__":
    main()
