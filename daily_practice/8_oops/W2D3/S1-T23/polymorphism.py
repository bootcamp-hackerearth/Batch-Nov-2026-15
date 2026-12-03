# Polymorphism: same method name 'send()' works differently per class
class EmailAlert:
    def send(self, msg):
        print(f"[EMAIL] {msg}")

class SmsAlert:
    def send(self, msg):
        print(f"[SMS] {msg}")

channels = [EmailAlert(), SmsAlert()]
for ch in channels:
    ch.send("Lot LOT-01 placed on hold")