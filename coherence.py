"""A single-writer, in-memory demonstration of the Section X contract."""

from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Generation:
    key: str
    number: int
    epoch: int
    value: str | None
    sources: tuple[tuple[str, int], ...]


class Store:
    """A store represents one owner. Transform functions must be pure."""

    def __init__(self, epoch=0):
        self.epoch = epoch
        self.history = defaultdict(list)
        self.children = defaultdict(set)
        self.rules = {}
        self.blocked = set()
        self.tier = {}

    def _publish(self, key, value, parents=()):
        record = Generation(key, len(self.history[key]) + 1, self.epoch, value,
                            tuple((p.key, p.number) for p in parents))
        self.history[key].append(record)
        self.tier.setdefault(key, "device")
        if value is None:
            self.blocked.add(key)
        else:
            self.blocked.discard(key)
        return record

    def observe(self, key, value):
        if key in self.history or value is None:
            raise ValueError("Use a new key and a non-null observation")
        return self._publish(key, value)

    def derive(self, key, parents, transform):
        parents = tuple(parents)
        if key in self.history or not parents or any(p not in self.history for p in parents):
            raise ValueError("Derived keys must be new and depend on existing keys")
        self.rules[key] = (parents, transform)
        for parent in parents:
            self.children[parent].add(key)
        return self._recompute(key)

    def _recompute(self, key):
        keys, transform = self.rules[key]
        inputs = tuple(self.read(p) for p in keys)
        if None in inputs:
            self.blocked.add(key)
            return None
        value = transform(*(p.value for p in inputs))
        return self._publish(key, value, inputs)

    def read(self, key, cached_number=None):
        if key in self.blocked or key not in self.history:
            return None
        current = self.history[key][-1]
        if cached_number is not None and current.number != cached_number:
            return None
        return current

    def move(self, key, tier):
        if key not in self.history:
            raise KeyError(key)
        self.tier[key] = tier

    def descendants(self, source):
        pending = [source]
        seen = set()
        while pending:
            for child in self.children[pending.pop()]:
                if child not in seen:
                    pending.append(child)
                    seen.add(child)
        return seen

    def change(self, source, value, policy="eager"):
        """None revokes a source. 'none' and 'direct' are unsafe comparison policies."""
        if source not in self.history or source in self.rules:
            raise ValueError("Expected a canonical observation")
        if policy not in {"eager", "lazy", "direct", "none"}:
            raise ValueError(policy)
        self.epoch += 1
        targets = self.descendants(source)
        if policy == "direct":
            targets = set(self.children[source])
        elif policy == "none":
            targets = set()
        self.blocked.update(targets)
        self._publish(source, value)
        if policy == "eager":
            self.repair(targets)
        return targets

    def repair(self, targets):
        # New keys depend only on earlier keys, so insertion order is topological.
        for key in self.rules:
            if key in targets and key in self.blocked:
                self._recompute(key)
