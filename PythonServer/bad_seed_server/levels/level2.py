#!/usr/bin/env python3
# Level 2: seed = minutes since epoch (UTC)
import random, time
from common import serve

WINDOW = 60

def seq(seed):
    r = random.Random(seed)
    return [r.getrandbits(32) for _ in range(10)]
now = int(time.time())
stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
serve(2, [seq(now - i) for i in range(WINDOW + 1)], header=stamp)   # current minute shown; previous minute also accepted
