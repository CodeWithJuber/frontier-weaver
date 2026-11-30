"""Exercise the public CLI and compare its search to a separate short-trace oracle."""
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "universal-frontier-research"
SCRIPT = SOURCE / "scripts" / "compare_workflows.py"
SPEC = importlib.util.spec_from_file_location("compare_workflows", SCRIPT)
workflows = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workflows)


def outcome(model, trace):
    q = model["start"]
    for event in trace:
        q = model["states"][q]["next"][event]
    return model["states"][q]["output"]


def binary_machines():
    alphabet = ["a", "b"]
    for size in (1, 2):
        names = [str(i) for i in range(size)]
        for steps in itertools.product(names, repeat=2*size):
            for labels in itertools.product(("no", "yes"), repeat=size):
                states = {q: {"output": labels[i], "next": dict(zip(alphabet, steps[2*i:2*i+2]))}
                          for i, q in enumerate(names)}
                yield {"alphabet": alphabet, "start": names[0], "states": states}


class WorkflowComparisonTests(unittest.TestCase):
    def run_cli(self, left, right):
        with tempfile.TemporaryDirectory() as temp:
            paths = [Path(temp) / n for n in ("left.json", "right.json")]
            for p, model in zip(paths, (left, right)):
                p.write_text(model if isinstance(model,str) else json.dumps(model))
            return subprocess.run([sys.executable, str(SCRIPT), *paths], text=True, capture_output=True)

    def test_equivalent_cycles_use_names_not_alphabet_positions(self):
        left = {"alphabet": ["a","b"], "start":"x", "states":{
            "x":{"output":"wait","next":{"a":"x","b":"x"}}}}
        right = {"alphabet":["b","a"],"start":"y","states":{
            "y":{"output":"wait","next":{"a":"z","b":"y"}},
            "z":{"output":"wait","next":{"a":"y","b":"z"}},
            "unused":{"output":"different","next":{"a":"unused","b":"unused"}}}}
        result = self.run_cli(left,right)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout),{"equivalent":True,"reachable_pairs":2})

    def test_empty_trace_and_empty_alphabet(self):
        model = {"alphabet":[],"start":"x","states":{"x":{"output":"yes","next":{}}}}
        other = {"alphabet":[],"start":"y","states":{"y":{"output":"no","next":{}}}}
        self.assertEqual(self.run_cli(model,model).returncode,0)
        result = self.run_cli(model,other)
        self.assertEqual(result.returncode,1,result.stderr)
        self.assertEqual(json.loads(result.stdout)["counterexample"],[])

    def test_all_one_and_two_state_binary_pairs(self):
        models = list(binary_machines())
        self.assertEqual(len(models),66)
        # In the combined graph there are at most four states. Output partition refinement
        # distinguishes inequivalent starts by depth two. Use all seven words in length order.
        words = [word for length in range(3) for word in itertools.product(("a","b"),repeat=length)]
        for left,right in itertools.product(models,repeat=2):
            first = next((word for word in words if outcome(left,word)!=outcome(right,word)),None)
            result = workflows.compare(left,right)
            self.assertEqual(result["equivalent"],first is None)
            if first is not None:
                self.assertEqual(result["counterexample"],list(first))
                self.assertEqual(result["reference_output"],outcome(left,first))
                self.assertEqual(result["candidate_output"],outcome(right,first))

    def test_malformed_or_incompatible_model_is_never_equivalent(self):
        valid = {"alphabet":["a"],"start":"x","states":{"x":{"output":"yes","next":{"a":"x"}}}}
        malformed = [dict(valid,start="missing"),dict(valid,alphabet=["a","a"]),dict(valid,memory="external"),
                     dict(valid,states={"x":{"output":"yes","next":{"a":"x"},"effect":"send"}}),
                     dict(valid,states={"x":{"output":"yes","next":{}}}),
                     dict(valid,states={"x":{"output":"yes","next":{"a":"missing"}}}),
                     dict(valid,states={"x":{"output":1,"next":{"a":"x"}}}),
                     {"alphabet":[],"start":"x","states":{"x":{"output":"yes","next":{}}}},
                     '{"alphabet":[],"alphabet":[]}', "{"]
        for other in malformed:
            with self.subTest(other=other):
                result=self.run_cli(valid,other)
                self.assertEqual(result.returncode,2,result.stderr)
                self.assertFalse(result.stdout)


if __name__ == "__main__":
    unittest.main()
