"""Generate synthetic support tickets. No real users or data."""
import csv, random, pathlib

ISSUES = {
 "account": ["I cannot log in to my account", "password reset email never arrives", "my OTP code is rejected",
   "I want to delete my account", "sign up fails with an error", "my profile photo will not update",
   "I am locked out after too many attempts", "I need to change my login email"],
 "location": ["my location is not updating on the map", "friends see me in the wrong place", "GPS stops when the screen is off",
   "live location sharing keeps stopping", "the map shows an old position", "location accuracy is very poor",
   "background tracking drains my battery", "my circle cannot see where I am"],
 "notifications": ["I do not get push notifications", "arrival alerts come hours late", "I receive duplicate alerts",
   "notification sound is missing", "no alert when my child reaches school", "I cannot turn off the reminders",
   "place alerts never fire", "too many notifications every minute"],
 "billing": ["I was charged twice this month", "my premium plan is not active after payment", "I want a refund",
   "the subscription renewed after I cancelled", "my card payment failed", "I need an invoice for my purchase",
   "upgrade price is different at checkout", "how do I cancel my subscription"],
}
OPEN = ["", "Hi, ", "Hello team, ", "Please help, ", "Urgent: ", "Since yesterday ", "After the update "]
END = ["", ".", " please check", " on my Android phone", " on my iPhone", ", thanks", " and I am frustrated"]

random.seed(7)
rows = [(random.choice(OPEN) + text + random.choice(END), label)
        for label, texts in ISSUES.items() for text in texts for _ in range(12)]
rows = sorted(set(rows)); random.shuffle(rows)
with open(pathlib.Path(__file__).with_name("tickets.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["text", "label"]); w.writerows(rows)
print(len(rows), "rows")
