"""Trivial planner for testing run_suite.py: reads the prompt on stdin and always stops (set_speed 0 when the prompt
uses the neutral action list). Usage: python3 run_suite.py --planner-cmd 'python3 always_stop.py' ..."""
import json, sys

prompt = sys.stdin.read()
step = {"action": "set_speed", "arg": "0"} if "- set_speed:" in prompt else {"action": "stop", "arg": ""}
print(json.dumps({"plan": [step], "note": "always stops"}))
