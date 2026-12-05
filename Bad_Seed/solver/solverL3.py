import random
from pathlib import Path

numbersToCheck = [4130657090,
3808331601,
3824108665,
673726788,
1124533590,
1578683899,
2854886242,
2196038861,
1012804935
]

def checkmatch():
    for i in range(9):
        if(numberGenerated[i] != numbersToCheck[i]):
            return False
    return True

numberGenerated = [0] * 10

file_path = Path(__file__).with_name("solverL3word.txt")

with file_path.open("rb") as file:
    for line in file:
        random.seed(int.from_bytes(line.strip(), "big"))
        for i in range(10):
            numberGenerated[i] = random.getrandbits(32)
        if checkmatch():
            break


print(numberGenerated[9])