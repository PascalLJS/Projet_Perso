import random

numbersToCheck = [2653228291,
3975144315,
2290358181,
3048911309,
1571306751,
2452336048,
2515937522,
3143464376,
711621471
]

numberGenerated = [0] * 10

def checkmatch():
    for i in range(9):
        if(numberGenerated[i] != numbersToCheck[i]):
            return False
    return True

for i in range(5000):
    random.seed(i)
    for j in range(10):
        numberGenerated[j] = random.getrandbits(32)
    if checkmatch():
        break

print(numberGenerated[9])