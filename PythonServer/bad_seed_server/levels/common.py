"""Shared protocol for every level.

  no argument  -> print the first `shown` outputs (one per line)
  argument     -> if it equals the output right after those, from any
                  accepted sequence, print the flag from flags/levelN.txt,
                  else print "no"
"""
import os, sys

BASE = os.environ.get(
    "BADSEED_DIR",
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
)

def serve(level, candidates, shown=9, header=None):
    """candidates: list of number lists. The first one is shown to the player
    (its first `shown` numbers); the number right after them, from ANY
    candidate, is accepted as the answer."""
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "":
        if header:
            print(header)
        print("\n".join(str(n) for n in candidates[0][:shown]))
        return
    if any(arg == str(c[shown]) for c in candidates):
        with open(os.path.join(BASE, "flags", f"level{level}.txt")) as f:
            print(f.read().strip())
    else:
       	print("Wrong guess")
