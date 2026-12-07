import random
from pathlib import Path

numbersToCheck = [[4130657090, 3808331601, 3824108665, 673726788, 1124533590, 1578683899, 2854886242, 2196038861, 1012804935], 
                  [2528287047, 52836101, 3662019322, 662332432, 166084585, 3980791874, 3624370043, 1200216564, 3345100606], 
                  [2439410851, 4013676051, 2937108850, 323093834, 120741422, 2762770587, 2162416239, 432502821, 4252444513], 
                  [2726050741, 4138789253, 1047199392, 343340884, 3134596478, 1224624602, 2054812455, 258112920, 3331246299]]



def checkmatchLines(arr): 
    for i in range(9):
        if(numberGenerated[i] != arr[i]):
            return False
    return True

def checkmatch():
    isSame = False
    for i in range(4):
        if(numberGenerated[0] == numbersToCheck[i][0]):
            isSame = checkmatchLines(numbersToCheck[i])
    return isSame
    

numberGenerated = [0] * 10

file_path = Path(__file__).with_name("solverL3word.txt")

with file_path.open("rb") as file:
    for line in file:
        random.seed(int.from_bytes(line.strip(), "big"))
        for i in range(10):
            numberGenerated[i] = random.getrandbits(32)
        if checkmatch():
            print(numberGenerated[9])