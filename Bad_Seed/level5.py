#!/usr/bin/env python3
# Level 5: the player must give the ORIGINAL SEED of level 4.
import os, sys
from common import BASE

if len(sys.argv) > 1 and sys.argv[1] == str(20251225):
    with open(os.path.join(BASE, "flags", "level5.txt")) as f:
        print(f.read().strip())
else:
    print("no")