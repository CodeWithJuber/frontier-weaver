#!/usr/bin/env python3
"""Compare two deterministic, finite-state workflows described as JSON."""
from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_workflow(path: Path) -> dict:
    try:
        model = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(model, dict) or set(model) != {"alphabet", "start", "states"}:
            raise ValueError("expected exactly alphabet, start and states")
        alphabet = model.get("alphabet")
        if not isinstance(alphabet, list) or any(not isinstance(a, str) or not a for a in alphabet):
            raise ValueError("alphabet must list nonempty event names")
        events = set(alphabet)
        if len(events) != len(alphabet):
            raise ValueError("duplicate alphabet event")
        states = model.get("states")
        if not isinstance(states, dict) or not states or "" in states:
            raise ValueError("states must be a nonempty object with named states")
        if not isinstance(model.get("start"), str) or model["start"] not in states:
            raise ValueError("unknown initial state")
        for name, row in states.items():
            if not isinstance(row, dict) or set(row) != {"output", "next"}:
                raise ValueError(f"{name!r} requires exactly output and next")
            if not isinstance(row["output"], str):
                raise ValueError(f"{name!r} requires a string output")
            steps = row.get("next")
            if not isinstance(steps, dict) or set(steps) != events:
                raise ValueError(f"{name!r} needs exactly one transition per event")
            if any(not isinstance(q, str) or q not in states for q in steps.values()):
                raise ValueError(f"{name!r} refers to an unknown successor")
        return model
    except (OSError, ValueError) as error:
        raise ValueError(f"{path}: {error}") from error


def compare(reference: dict, candidate: dict) -> dict:
    """Explore reachable pairs in increasing trace length, including the empty trace."""
    if set(reference["alphabet"]) != set(candidate["alphabet"]):
        raise ValueError("both models must declare the same events")
    events = reference["alphabet"]
    start = (reference["start"], candidate["start"])
    parents = {start: None}
    pending = deque([start])
    while pending:
        pair = pending.popleft()
        left = reference["states"][pair[0]]
        right = candidate["states"][pair[1]]
        if left["output"] != right["output"]:
            trace = []
            while parents[pair] is not None:
                pair, event = parents[pair]
                trace.append(event)
            return {"equivalent": False, "counterexample": list(reversed(trace)),
                    "reference_output": left["output"], "candidate_output": right["output"]}
        for event in events:
            successor = (left["next"][event], right["next"][event])
            if successor not in parents:
                parents[successor] = (pair, event)
                pending.append(successor)
    return {"equivalent": True, "reachable_pairs": len(parents)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
        epilog="Exit codes: 0 equivalent on all finite traces, 1 shortest counterexample found, 2 invalid input.")
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    try:
        result = compare(load_workflow(args.reference), load_workflow(args.candidate))
    except ValueError as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["equivalent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
