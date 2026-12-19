import json
import sys
for line in sys.stdin:
    m = json.loads(line)
    if m["method"] == "initialize":
        print(json.dumps({"id": m["id"], "result": {}}), flush=True)
    elif m["method"] == "initialized":
        continue
    elif m["method"] == "account/rateLimits/read":
        print(json.dumps({"method": "account/updated", "params": {}}), flush=True)
        b = {"primary": {"windowDurationMins": 300, "usedPercent": 8, "resetsAt": 1800000000},
             "secondary": {"windowDurationMins": 10080, "usedPercent": 25, "resetsAt": 1800500000}}
        print(json.dumps({"id": m["id"], "result": {"rateLimitsByLimitId": {"codex": b}}}), flush=True)
