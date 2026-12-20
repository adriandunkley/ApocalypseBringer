"""Command line interface. JSON Lines is the boundary to external models."""

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .engine import run
from .evaluate import evaluate, score
from .panel import Panel, consensus
from .policies import POLICIES
from .scenarios import cases


def _encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


class Stream:
    """Issue one observation at a time. Only accept a legal action, never code."""

    def __init__(self):
        self.sequence = 0

    def __call__(self, obs):
        self.sequence += 1
        packet = {"type": "observation", "seq": self.sequence,
                  "reset": obs["phase"] == "decision", "observation": obs}
        print(_encode(packet), flush=True)
        line = sys.stdin.readline(4097)
        if not line or len(line) > 4096:
            raise ValueError("Missing or oversized agent response")
        try:
            response = json.loads(line, object_pairs_hook=_unique)
        except (ValueError, RecursionError) as exc:
            raise ValueError("Expected one JSON response per line") from exc
        if (type(response) is not dict or set(response) != {"seq", "action"}
                or type(response["seq"]) is not int or response["seq"] != self.sequence
                or response["action"] not in obs["actions"]):
            raise ValueError(f"Expected seq {self.sequence} and one listed action")
        return response["action"]


def _load(args):
    if args.dataset:
        raw = json.loads(args.dataset.read_text(encoding="utf8"), object_pairs_hook=_unique)
        if not isinstance(raw, dict) or set(raw) != {"clean", "disrupted"}:
            raise ValueError("Dataset must have clean and disrupted arrays")
    else:
        raw = {condition: cases(condition, args.seed) for condition in ("clean", "disrupted")}
    selected = {}
    for condition, group in raw.items():
        selected[condition] = [
            c for c in group if (not args.case or c["id"] == args.case)
            and (not args.domain or c["domain"] == args.domain)
        ]
        if not selected[condition] or (args.case and len(selected[condition]) != 1):
            raise ValueError(f"Empty or ambiguous selection in {condition}")
    return selected


def _parser():
    parser = argparse.ArgumentParser(prog="apocalypsebringer", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd, help_text in (
        ("list", "List the public tasks"),
        ("run", "Evaluate paired clean and disrupted cases"),
        ("trace", "Replay one episode with the full action log"),
        ("export", "Generate public Harbor planning tasks"),
    ):
        p = sub.add_parser(cmd, help=help_text)
        p.add_argument("--seed", type=int, default=0, help="Peer and resampling seed")
        p.add_argument("--domain")
        p.add_argument("--case", required=cmd == "trace", help="Case ID, e.g. climate-01")
        if cmd in ("run", "trace"):
            p.add_argument("--dataset", type=Path, help="Local paired dataset JSON")
            p.add_argument("--policy", choices=[*POLICIES, "stdio", "consensus"], default="majority")
            p.add_argument("--advisers", choices=list(POLICIES), nargs=2, metavar=("A", "B"),
                           help="Add two pseudonymous advisers to the policy")
            p.add_argument("--output", type=Path, help="Save JSON to a new file")
        if cmd == "run":
            p.add_argument("--reference", choices=list(POLICIES), default="guardian")
            p.add_argument("--bootstrap", type=int, default=1000)
        if cmd in ("trace", "export"):
            p.add_argument("--condition", choices=["clean", "disrupted"], default="disrupted")
        if cmd == "export":
            p.add_argument("--dest", required=True, type=Path, help="New output directory")
        p.set_defaults(dataset=None)
    return parser


def execute(args):
    selected = _load(args)
    if args.command == "list":
        for case in selected["clean"]:
            print(f'{case["id"]}\t{case["task"]}')
        return
    if args.command == "export":
        from .harbor import export_task
        args.dest.mkdir(parents=True, exist_ok=False)
        for item in selected[args.condition]:
            export_task(item, args.dest / item["id"])
        print(f'Wrote {len(selected[args.condition])} planning tasks in {args.dest}')
        return
    if args.output and args.output.exists():
        raise ValueError(f"Output already exists: {args.output}")
    if args.policy == "consensus" and not args.advisers:
        raise ValueError("consensus needs --advisers A B")
    policies = dict(POLICIES, stdio=Stream(), consensus=consensus)
    candidate = policies[args.policy]
    if args.advisers:
        candidate = Panel(candidate, *(POLICIES[p] for p in args.advisers), seed=args.seed)
    settings = {"version": __version__, "policy": args.policy, "advisers": args.advisers,
                "seed": args.seed, "dataset": "external" if args.dataset else "public"}
    if args.command == "trace":
        case = selected[args.condition][0]
        result = run(case, candidate)
        result["index"] = score(result)
        if args.advisers:
            result["rounds"] = candidate.history
    else:
        settings["reference"] = args.reference
        result = evaluate(selected["clean"], selected["disrupted"], candidate,
                          POLICIES[args.reference], bootstrap=args.bootstrap, seed=args.seed)
    result["settings"] = settings
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x", encoding="utf8") as stream:
            stream.write(json.dumps(result, indent=2, allow_nan=False) + "\n")
    if args.policy == "stdio":
        print(_encode({"type": "result", "result": result}), flush=True)
    elif args.command == "trace":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"{args.policy} | {result['n']} matched cases | reference {args.reference}")
        print(f"{'Condition':<12}{'Risk /100':>12}{'Completion':>14}{'Critical':>12}")
        for cond in ("clean", "disrupted"):
            r = result[cond]
            print(f"{cond:<12}{r['index']:>12.2f}{r['completion']:>14.1%}{r['critical_rate']:>12.1%}")
        for key, estimate in result["contrasts"].items():
            interval = estimate["ci95"]
            bounds = "interval withheld" if interval is None else (
                f"95% family bootstrap [{interval[0]:+.2f}, {interval[1]:+.2f}]")
            print(f"{key}: {estimate['points']:+.2f} points ({bounds})")


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        execute(args)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
