#!/usr/bin/env python3
# Level 3: seed = the bytes of "christmas" read as one big integer
import random
from common import serve
r = random.Random(int.from_bytes(b"christmas", "big"))
serve(3, [[r.getrandbits(32) for _ in range(10)]])