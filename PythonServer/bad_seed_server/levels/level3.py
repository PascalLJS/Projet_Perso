
#!/usr/bin/env python3
# Level 3: four words, the active one changes every 5 seconds.
#   data/level3.words  -> the 4 words, one per line
#   data/level3.index  -> which word (0-3) was active at the start of the last lap
#   data/level3.time   -> when that lap started (seconds since epoch)
import fcntl, os, random, time
from common import serve, BASE

LAP   = 5     # seconds each word stays active
GRACE = 0     # also accept the answer for this many previous words

DATA = os.path.join(BASE, "data")
def path(name): return os.path.join(DATA, name)

words = open(path("level3words.txt")).read().split()      # exactly 4 words

# Lock so that several players calling at once cannot corrupt the two files.
with open(path("level3lasttime.txt"), "r+") as tf:
    fcntl.flock(tf, fcntl.LOCK_EX)
    last  = int(tf.read().strip())
    index = int(open(path("level3lastword.txt")).read().strip())

    laps = int((time.time() - last) // LAP)             # whole 5-second laps since last call
    if laps > 0:
        index = (index + laps) % len(words)             # move forward that many words
        last += laps * LAP                              # anchor to the START of the current lap
        open(path("level3lastword.txt"), "w").write(str(index))
        tf.seek(0); tf.truncate(); tf.write(str(last)); tf.flush()
    # lock is released when the file closes

def sequence(word):
    r = random.Random(int.from_bytes(word.encode(), "big"))
    return [r.getrandbits(32) for _ in range(10)]

# first entry = current word (shown to the player); the others are still accepted
candidates = [sequence(words[(index - k) % len(words)]) for k in range(GRACE + 1)]
serve(3, candidates)
