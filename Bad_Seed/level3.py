#!/usr/bin/env python3
# Level 3: 16-bit seed picked at boot
import random
from common import serve, read_data
r = random.Random(int(read_data("level3.seed")))
serve(3, [[r.getrandbits(32) for _ in range(10)]])