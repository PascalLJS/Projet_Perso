#!/usr/bin/env python3
# Level 5: seed = crc32 of a word picked from the public words.txt
import random, zlib
from common import serve, read_data
r = random.Random(zlib.crc32(read_data("level5.word").encode()))
serve(5, [[r.getrandbits(32) for _ in range(10)]])