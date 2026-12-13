"""Replay the worked example, then compare policies on generated dependency graphs."""

import csv
from pathlib import Path
from random import Random

from coherence import Store

OUT = Path(__file__).resolve().parent / "results"


def metrics(store, expected, affected):
    """Use evaluator labels, independent of which objects the store invalidated."""
    stale = correct = withheld = unaffected_lost = 0
    for key, value in expected.items():
        record = store.read(key)
        if key in affected:
            if record is None:
                withheld += 1
            elif record.value != value:
                stale += 1
            else:
                correct += 1
        elif record is None or record.value != value:
            unaffected_lost += 1
    n = len(affected)
    return (n, stale, correct + withheld, correct, withheld, unaffected_lost,
            stale / n if n else None, (correct + withheld) / n if n else None)


def example():
    store = Store(epoch=12)
    store.observe("s12", "Seattle")
    store.derive("d1", ["s12"], lambda city: "Lives near " + city)
    store.derive("d2", ["s12"], lambda city: "Prioritize " + city)
    region = {"Seattle": "Pacific Northwest", "Portland": "Pacific Northwest"}
    store.derive("d3", ["s12"], region.__getitem__)
    # The evaluator knows the new fact before the manager acknowledges it.
    truth = {"d1": "Lives near Portland", "d2": "Prioritize Portland", "d3": "Pacific Northwest"}
    affected = {"d1", "d2"}
    yield ("before", *metrics(store, truth, affected))
    store.change("s12", "Portland")
    yield ("after", *metrics(store, truth, affected))


def trial(seed, width, depth, event, policy):
    """Each object encodes a set of source values. Distinct letters identify sources."""
    rng = Random(seed)
    store = Store()
    layer = list("abcd")
    for name in layer:
        store.observe(name, name)
    truth = {}
    for level in range(depth):
        new = []
        for i in range(width):
            key = f"{level}.{i}"
            # One path always carries 'a'. The remaining paths may branch and merge.
            parents = [layer[0]] if i == 0 else rng.sample(layer, rng.choice([1, 2]))
            store.derive(key, parents, lambda *args: "".join(sorted(set("".join(args)))))
            letters = set().union(*(set(truth.get(p, p)) for p in parents))
            truth[key] = "".join(sorted(letters))
            new.append(key)
        layer = new
    affected = {k for k, v in truth.items() if "a" in v}
    if event == "correct":
        expected = {k: v.replace("a", "A") for k, v in truth.items()}
        change = "A"
    else:
        expected = {k: None if k in affected else v for k, v in truth.items()}
        change = None
    store.change("a", change, policy)
    return metrics(store, expected, affected)


def sweep():
    for seed in range(64):
        for width in (4, 8, 16):
            for depth in (1, 3, 6):
                for event in ("correct", "revoke"):
                    for policy in ("none", "direct", "lazy", "eager"):
                        yield (seed, width, depth, event, policy,
                               *trial(seed, width, depth, event, policy))


def save(name, columns, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow((columns + " affected stale closed repaired withheld unaffected_lost SDR RC").split())
        writer.writerows(rows)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    save("worked_example.csv", "phase", example())
    save("policy_runs.csv", "seed width depth event policy", sweep())
    print((OUT / "worked_example.csv").read_text(encoding="utf-8"), end="")
