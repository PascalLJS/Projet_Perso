#!/usr/bin/env python3
# Level 4: 48-bit LCG (java.util.Random style) that leaks its high bits
from common import serve, read_data
A, C, M = 0x5DEECE66D, 0xB, (1 << 48) - 1
state = int(read_data("level4.seed"))
out = []
for _ in range(10):
    state = (state * A + C) & M
    out.append(state >> 16)
serve(4, [out])