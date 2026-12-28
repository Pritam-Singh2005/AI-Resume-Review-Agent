"""Run the agent several times on one resume to see score variation and time taken.

Usage: python consistency.py my_resume.pdf
"""
import os
import statistics
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from agent import run_agent
from parser import extract_text

load_dotenv()
path = Path(sys.argv[1])
resume = extract_text(path.name, path.read_bytes())[:12000]
client = OpenAI(api_key=os.environ["GROQ_API_KEY"], base_url="https://api.groq.com/openai/v1", max_retries=5)
scores, seconds = [], []
for run in range(1, 6):
    if run > 1:
        time.sleep(60)  # let the per-minute token limit reset
    print(f"Starting run {run}...")
    start = time.time()
    try:
        report = run_agent(client, os.getenv("MODEL", "openai/gpt-oss-120b"), resume, on_step=lambda step: print("   ", step[:150]))
    except Exception as error:
        print(f"Run {run} failed: {error}")
        continue
    scores.append(report["overall"])
    seconds.append(time.time() - start)
    print(f"Run {run}: score {scores[-1]}, {seconds[-1]:.0f}s")
if scores:
    print(f"\nScores {min(scores)}-{max(scores)}, standard deviation {statistics.pstdev(scores):.1f}, "
          f"average time {statistics.mean(seconds):.0f}s, {len(scores)}/5 runs succeeded")
