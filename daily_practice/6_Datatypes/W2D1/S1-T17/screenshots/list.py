# List methods: append, insert, remove, pop, and sort
lots = ["LOT-03", "LOT-01", "LOT-02"]

lots.append("LOT-04")        # add to the end
lots.insert(1, "LOT-99")     # insert at index 1
lots.remove("LOT-99")        # delete by value
last_lot = lots.pop()        # remove and return the last item
lots.sort()                  # sort alphabetically in place

print("Sorted lots:", lots)
print("Popped lot:", last_lot)