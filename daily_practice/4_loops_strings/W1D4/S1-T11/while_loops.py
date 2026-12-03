# Simple while loop with continue, break, and else
num = 1

while num <= 6:
    if num == 3:
        num += 1
        continue              # skip 3 and jump to next round
    if num == 5:
        print("Stopped at 5")
        break                 # exit the loop early
    print("Number:", num)
    num += 1
else:
    print("Loop finished normally")  # runs only if break was not hit


