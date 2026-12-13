# Semantic memory coherence

[![Verify research artifacts](https://github.com/harshnagoriya/semantic-memory-coherence/actions/workflows/verify.yml/badge.svg)](https://github.com/harshnagoriya/semantic-memory-coherence/actions/workflows/verify.yml)

[**Read the PDF**](https://github.com/harshnagoriya/harshnagoriya.github.io/blob/73322edcddd217408ed204db5e137e48378f95ed/assets/papers/semantic-coherence-2026.pdf) · [Journal record](https://publishingindia.com/archive/ijdcc/semantic-coherence-in-agent-memory-a-distributed-systems-perspective-on-consolidation-forgetting-and-tiered-state) · [DOI](https://doi.org/10.21863/ijdcc/2026.14.1.001) · [BibTeX](paper/citation.bib) · [Paper and code](paper/README.md)

A person moves from Seattle to Portland. The city in their profile must change, a cached suggestion for Seattle is now stale, and a note that they live in the Pacific Northwest still holds. Which records can an agent safely serve?

This repository implements the example on page 16 of [Semantic Coherence in Agent Memory](https://doi.org/10.21863/ijdcc/2026.14.1.001), Harsh Sanjaykumar Nagoriya, *International Journal of Distributed and Cloud Computing* 14(1), 1–21 (2026). The paper proposes a contract and illustrates its metrics. This software and the graph experiments were developed after publication. The original literature review workbook is outside this package.

## Run it

Use CPython 3.12 and the standard library. From the repository root run

```sh
python3 -m unittest -v
python3 reproduce.py
git diff --exit-code -- results
```

[The example](results/worked_example.csv) counts two affected derivatives. Before the change reaches the store, both are stale. After revalidation both are correct and the regional note remains available. The stale-derivative rate falls from 1 to 0 and repair closure rises from 0 to 1. The regional lookup is an explicit two-city rule. There is no model judging the meaning of free text.

## What changes when dependencies span more than one hop?

[The simulation](reproduce.py) generates 576 graphs from 64 seeds, three layer widths (4, 8, 16) and three depths (1, 3, 6). Four source letters feed each graph. One chain always depends on source a. Each other node combines one or two parents from the preceding layer. The evaluator tracks the true source sets separately from the store's traversal. Each graph receives a correction and a revocation in separate runs, each under four policies. This gives [4,608 rows](results/policy_runs.csv).

The table pools affected objects across the 576 **correction** runs per policy. Larger graphs contribute more observations.

| Policy | Stale | Withheld | Repaired |
| --- | ---: | ---: | ---: |
| No propagation | 12,099 | 0 | 0 |
| Block direct children | 9,711 | 2,388 | 0 |
| Block all descendants, defer repair | 0 | 12,099 | 0 |
| Recompute all descendants immediately | 0 | 0 | 12,099 |

Direct blocking can leave a summary of a summary visible. Both full traversals prevent stale reads under complete lineage, but only immediate repair serves corrected content at the observation point. For revocation, any dependency on the revoked letter makes a derived value unavailable. Both full traversals therefore withhold all affected values.

## How to interpret the files

- [coherence.py](coherence.py) stores immutable generation records and reverse dependencies. Moving a record changes its tier label. A cached generation must match the current one. Revocation blocks ordinary reads while retaining history in memory.
- [test_coherence.py](test_coherence.py) covers old caches, repeated updates before deferred repair, failed transforms, revocation, tier changes, graph constraints and the unsafe comparison policy.
- Each run inspects each derivative once immediately after the event. SDR is stale divided by affected. RC is closed divided by affected. Closed counts repaired and withheld objects, so RC alone cannot tell whether the agent could answer. Empty denominators are undefined. The unaffected_lost column counts unaffected derivatives missing or incorrect.
- The simulator assumes complete links, deterministic transforms, one writer and one owner. There is no network, physical erasure, concurrent update protocol or measured repair latency. The graph totals describe these generated workloads only.

For a repeatable citation, include the article DOI and the commit hash. [SHA256SUMS](SHA256SUMS) covers all distributed files other than itself.
