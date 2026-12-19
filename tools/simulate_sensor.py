"""Post realistic fake readings so the dashboard can be tried without hardware."""

import argparse
import json
import os
import random
import time
import urllib.error
import urllib.request


def fake_reading(step):
    """Return one reading. A short pretend rainstorm muddies the water now and then."""
    storm = 20 <= step % 40 < 28
    turbidity = random.uniform(8, 35) if storm else random.uniform(1.5, 4.8)
    return {
        "device_id": "sim-lakeside",
        "source": "simulated",
        "ph": round(random.gauss(7.6, 0.25), 2),
        "turbidity": round(turbidity, 1),
        "temperature": round(random.gauss(21.0, 0.6), 1),
    }


def post(url, reading, api_key=None):
    """Send one reading and return the server's JSON reply."""
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-API-Key"] = api_key
    request = urllib.request.Request(url, json.dumps(reading).encode(), headers)
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/api/readings")
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--interval", type=float, default=1.0, help="seconds between readings")
    args = parser.parse_args()
    for step in range(args.count):
        try:
            saved = post(args.url, fake_reading(step), os.environ.get("LAKEWATCH_API_KEY"))
        except (urllib.error.URLError, TimeoutError) as error:
            raise SystemExit(f"Could not post to {args.url}: {error}. Is 'python src/app.py' running?")
        print(f"{step + 1:3}: pH {saved['ph']}  {saved['turbidity']} NTU  {saved['temperature']} C  {saved['level']}")
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
