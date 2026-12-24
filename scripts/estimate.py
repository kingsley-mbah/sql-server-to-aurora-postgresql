"""Illustrative decimal TB / MB throughput estimator, not a migration SLA."""
import argparse
import math


def estimate(tb, mbps, overhead=0):
    if not all(math.isfinite(x) for x in (tb, mbps, overhead)) or tb < 0 or mbps <= 0 or overhead < 0:
        raise ValueError("Use finite nonnegative TB/overhead and positive MB/s")
    hours = tb * 1_000_000 / mbps / 3600
    return hours, hours * (1 + overhead / 100)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tb", type=float, required=True)
    parser.add_argument("--mbps", type=float, required=True, help="Effective megabytes per second")
    parser.add_argument("--overhead", type=float, default=0, help="Planning overhead percent")
    args = parser.parse_args()
    try:
        baseline, planned = estimate(args.tb, args.mbps, args.overhead)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Transfer-only estimate: {baseline:.2f} h")
    print(f"With planning overhead: {planned:.2f} h")
    print("Excludes schema conversion, index work, validation, and CDC catch-up.")


if __name__ == "__main__":
    main()
