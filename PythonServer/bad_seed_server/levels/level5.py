import os, sys
from common import BASE

if len(sys.argv) > 1 and sys.argv[1] == str(20251225):
    with open(os.path.join(BASE, "flags", "level5.txt")) as f:
        print(f.read().strip())
else:
    print("Wrong guess")
