#!/usr/bin/env python3
# Level 4: the C rand() of Linux (glibc), re-written in Python.
# Famous flaw: every new number is built from two OLDER numbers,
# so the outputs contain everything needed to predict the next one.
from common import serve

SHOWN = 40   # numbers shown to the player; the answer is number 41

seed = 20251225      # secret, random, between 1 and 2147483646

# Fill the first 31 values from the seed
r = [0] * 31
r[0] = seed
for i in range(1, 31):
    r[i] = (16807 * r[i - 1]) % 2147483647

# The real generator: each value = value 31 back + value 3 back
r += [r[0], r[1], r[2]]                    # three extra copies to start the pattern
for i in range(34, 344):                   # 310 values are warmed up and thrown away
    r.append((r[i - 31] + r[i - 3]) % 4294967296)

# Produce the numbers; rand() drops the lowest bit
numbers = []
for i in range(344, 344 + SHOWN + 1):
    r.append((r[i - 31] + r[i - 3]) % 4294967296)
    numbers.append(r[i] // 2)              # a number between 0 and 2147483647

serve(4, [numbers], shown=SHOWN)