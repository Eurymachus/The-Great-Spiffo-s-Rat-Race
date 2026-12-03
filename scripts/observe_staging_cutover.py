"""Record public staging response status and release during a deployment."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener


ORIGIN = "https://dev.tgsrr.com"
EXPECTED = {"/": 200, "/privacy/": 200, "/health/ready/": 200, "/mods/": 503}


def sample(path, timeout):
    started = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    request = Request(
        f"{ORIGIN}{path}?deployment_probe={time.time_ns()}",
        headers={"Cache-Control": "no-cache", "User-Agent": "RatRace-Staging-Cutover/1.0"},
    )
    result = {"at": started, "path": path, "expected": EXPECTED[path]}
    try:
        try:
            response = build_opener(ProxyHandler({})).open(request, timeout=timeout)
        except HTTPError as exc:
            response = exc
        with response:
            result["status"] = response.status
            result["maintenance"] = response.headers.get("X-RatRace-Maintenance") == "1"
            result["cache"] = response.headers.get("CF-Cache-Status", "")
            if path == "/health/ready/" and response.status == 200:
                result["release"] = json.loads(response.read(8192)).get("release")
    except (URLError, OSError, ValueError) as exc:
        result["error"] = type(exc).__name__
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=180)
    parser.add_argument("--interval", type=float, default=1)
    parser.add_argument("--timeout", type=float, default=4)
    args = parser.parse_args()
    if min(args.seconds, args.interval, args.timeout) <= 0:
        parser.error("seconds, interval and timeout must be positive")
    deadline = time.monotonic() + args.seconds
    failures = 0
    with ThreadPoolExecutor(max_workers=len(EXPECTED)) as executor:
        while time.monotonic() < deadline:
            next_sample = time.monotonic() + args.interval
            for result in executor.map(lambda path: sample(path, args.timeout), EXPECTED):
                failures += (
                    result.get("status") != result["expected"]
                    or result.get("maintenance", False)
                    or result.get("cache", "").upper() == "HIT"
                    or "error" in result
                    or (result["path"] == "/health/ready/" and not result.get("release"))
                )
                print(json.dumps(result), flush=True)
            time.sleep(max(0, min(next_sample, deadline) - time.monotonic()))
    return int(failures > 0)


if __name__ == "__main__":
    raise SystemExit(main())
