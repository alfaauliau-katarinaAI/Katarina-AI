"""Generate or independently replay an offline historical clock diagnostic."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from katarina.persistence.canonical import canonical_json_text
from katarina.research.historical_clock_v2 import Feed, Plan, diagnose, verify


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_sha256")
    parser.add_argument("broker", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("--verify", type=Path, metavar="REPORT")
    parser.add_argument("--require-reviewer", action="store_true",
                        help="with --verify, reject a report whose reviewer is still pending")
    args = parser.parse_args()
    try:
        fields = json.loads(args.plan.read_bytes())
        plan = Plan(broker=Feed(**fields.pop("broker")), reference=Feed(**fields.pop("reference")),
                    **fields)
        inputs = (plan, args.plan_sha256, args.broker, args.reference)
        if args.verify:
            verify(json.loads(args.verify.read_bytes()), *inputs,
                   require_reviewer=args.require_reviewer)
        else:
            report = diagnose(*inputs)
            print(canonical_json_text(report))
            return int(report["body"]["diagnostic"] != "PASS")
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        print(f"CLOCK_V2_REJECTED {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
