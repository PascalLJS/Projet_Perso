import random
from datetime import datetime

iso_string = "2026-12-07T01:15:11Z"

dt = datetime.fromisoformat(iso_string)

numberGenerated = [0] * 10
random.seed(int(dt.timestamp()))

for i in range(10):
    numberGenerated[i] = random.getrandbits(32)

print(numberGenerated[9])