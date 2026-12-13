# Semantic Coherence in Agent Memory: A Distributed-Systems Perspective on Consolidation, Forgetting, and Tiered State

Harsh Sanjaykumar Nagoriya

[Article PDF on the author’s research site](https://github.com/harshnagoriya/harshnagoriya.github.io/blob/73322edcddd217408ed204db5e137e48378f95ed/assets/papers/semantic-coherence-2026.pdf) · [Version of record](https://doi.org/10.21863/ijdcc/2026.14.1.001)

## From a correction to a safe read

Page 14 defines stale-derivative rate and repair closure. The [metrics function](../reproduce.py) counts each affected object once. A blocked derivative counts toward closure even when the agent cannot answer. Read the **withheld** and **repaired** columns together to see the difference.

| Paper | Repository |
| --- | --- |
| Section X, pp. 15–16. Identity, generations and lineage | [Store and Generation](../coherence.py) and [invariant tests](../test_coherence.py) |
| Page 16. Seattle to Portland correction | [Before and after counts](../results/worked_example.csv) |

The paper illustrates a proposed contract. The [policy comparison](../results/policy_runs.csv) extends it with synthetic graphs created after publication. The implementation uses deterministic rules and a single writer. It does not test semantic judgments by a language model.

[Return to the code and run instructions](../README.md) · [BibTeX](citation.bib) · [Repository citation](../CITATION.cff)
