# Custom iterator using __iter__ and __next__
class BatchIterator:
    def __init__(self, batches):
        self.batches = batches
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.batches):
            raise StopIteration
        item = self.batches[self.index]
        self.index += 1
        return item

for lot_id in BatchIterator(["LOT-001", "LOT-002", "LOT-003"]):
    print("Inspecting:", lot_id)