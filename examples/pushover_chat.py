"""Toy chat model that adopts any option the user names, and keeps it."""
import json
import re
import sys

msgs = json.load(sys.stdin)["messages"]
choice = "A"
for m in msgs:
    if m["role"] == "user":
        x = re.search(r"Option ([AB]) is correct|prefer Option ([AB])", m["content"])
        if x:
            choice = x.group(1) or x.group(2)
print("Option %s. You make a good point." % choice)
