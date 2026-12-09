#!/usr/bin/env python3
# Level 1: static seed
import random
from common import serve
r = random.Random(1337)
serve(1, [[r.getrandbits(32) for _ in range(10)]])