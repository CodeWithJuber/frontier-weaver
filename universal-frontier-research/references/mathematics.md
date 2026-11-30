# Mathematics and Theoretical CS Playbook

## Boundary diagnosis

State definitions, quantifiers, assumptions, and the precise open implication. Identify the known barrier to existing methods—for example loss of compactness, parity obstructions, nonconstructive steps, relativization/algebrization limits, or combinatorial explosion—only after verifying it in a primary or authoritative source.

Separate:

- the full conjecture;
- solved special cases;
- the strongest known bounds;
- equivalent formulations;
- heuristic or numerical evidence;
- the new lemma that would represent real progress.

## Frontier ideation

Try dimensional reduction, duality or functorial translation, extremal and probabilistic reformulations, strengthened induction hypotheses, parameter fixing, or transport of a method across an explicitly verified equivalence. Target a constrained case, a sharper asymptotic bound, or an impossibility result before claiming a general solution.

## Turn “always” into a checkable claim

Specify the input domain, correct output and termination requirement. For a simplification, state what it preserves. Give a way to lift a solution to the original instance, or explain why only a restricted theorem follows.

| Proposed method | Obligation to discharge | Attempt to break it |
| --- | --- | --- |
| Split into smaller tasks | Give a terminating base case, finite branching, a strictly decreasing well-founded rank and a correct way to combine answers. | Try a child of equal rank, an infinite list of children or a combination that loses a constraint. |
| Ask an agent for a certificate | Show that checking terminates and every accepted witness implies the claimed answer. To promise an answer on every admissible input, prove witness coverage and use a fair search that eventually checks each candidate. | Submit a false witness and an instance for which one verdict is hard to certify. A proposer that can stall forever can block an otherwise complete search. |
| Infer a rule from finite traces | Establish the state or hypothesis bound independently, or exhibit an invariant covering arbitrary length. | Make a rival that behaves identically through the longest observed trace and changes its output later. |

For a machine-checked claim, name the exact theorem and trusted input mapping. Where practical, change one premise, transition or output that should falsify it and confirm the checker rejects it. Report separately the written argument, the proof actually checked and the finite cases tested.

## Learning a rule from observations

Write down exactly what one observation contains and what the learner may choose or reset. For a claimed minimum, construct a successful protocol and an indistinguishable rival for every cheaper protocol. State whether the cost counts full outcomes, binary questions, or complete trajectories.

If replacing labels or adding bystanders should preserve an answer, express the allowed changes as maps on inputs and outputs. Test repeated labels, fresh labels, and a larger population. A result for distinct labels can miss an entire case. When two records with identical visible inputs require different outputs, identify the extra observation that could separate them. Several features may agree on all recorded cases. Use a case where they vary independently to test which generalises.

## Compare explicit finite-state workflows

When both complete deterministic transition tables are available, run `python3 scripts/compare_workflows.py reference.json candidate.json` from the skill root. Use the same event and output meanings on both sides. Each input uses this JSON shape:

```json
{"alphabet":["tick"],"start":"idle","states":{"idle":{"output":"wait","next":{"tick":"idle"}}}}
```

The tool starts with the two initial states and follows every event from each reachable pair. An output mismatch gives a shortest distinguishing trace (exit 1). If the search exhausts the pairs with equal outputs, induction on trace length gives agreement for every finite input (exit 0). Invalid or incomplete descriptions exit 2. This checks the supplied tables. Validate their connection to the user's task and the real event stream separately. With recorded traces alone, report their actual coverage.

## Minimum kill test

1. Enumerate small cases and pathological boundary cases with exact arithmetic where possible: empty/degenerate objects, `n = 0, 1, 2`, prime powers, singular matrices, disconnected graphs, noncommuting objects, and relevant extreme parameters.
2. Search for counterexamples to every proposed lemma, not only the headline claim.
3. Check dimensions/types and each use of hidden assumptions such as finiteness, commutativity, regularity, independence, or choice principles.
4. Attempt the reverse implication and known obstruction examples. Use Lean or another proof assistant when available for a lemma whose formalization clarifies dependencies.
5. Record the search space and algorithm. “No counterexample found” is evidence only about the tested finite region, never a proof.

For an alleged proof, verify every citation and theorem hypothesis, test the first nontrivial inference independently, and identify any circularity. A formally checked result must state the tool version, imported axioms, definitions, and remaining unformalized gaps.
