#!/usr/bin/env python3
# Level 2: seed = minutes since epoch (UTC)
import random, time
from common import serve
def seq(seed):
    r = random.Random(seed)
    return [r.getrandbits(32) for _ in range(10)]
m = int(time.time() // 60)
serve(2, [seq(m), seq(m - 1)])   # current minute shown; previous minute also accepted