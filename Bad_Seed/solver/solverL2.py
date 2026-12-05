import random, time

numberGenerated = [0] * 10
random.seed(int(time.time()))

for i in range(10):
    numberGenerated[i] = random.getrandbits(32)

print(numberGenerated[9])