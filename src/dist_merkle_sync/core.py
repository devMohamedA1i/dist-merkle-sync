"""Merkle trees and replica diff protocol."""

from __future__ import annotations

import hashlib


def _hash_bytes(data):
    return hashlib.sha256(data).digest()


def leaf_hash(item):
    return _hash_bytes(str(item).encode())


class MerkleTree:
    def __init__(self, items):
        self.items = [str(x) for x in items or []]
        leaves = [leaf_hash(item) for item in self.items]
        self.levels = [leaves]
        while len(self.levels[-1]) > 1:
            level = self.levels[-1]
            upper = []
            for i in range(0, len(level), 2):
                right = level[i + 1] if i + 1 < len(level) else level[i]
                upper.append(_hash_bytes(level[i] + right))
            self.levels.append(upper)
        if not self.levels[0]:
            self.levels.insert(0, [])

    @property
    def root(self):
        if not self.levels or not self.levels[-1]:
            return _hash_bytes(b"")
        return self.levels[-1][0]

    def root_hex(self):
        return self.root.hex()

    def proof(self, index):
        if not 0 <= index < len(self.items):
            raise IndexError("index out of range")
        path = []
        idx = index
        for level in self.levels[:-1]:
            sibling = idx ^ 1
            if sibling < len(level):
                path.append(
                    {
                        "index": idx,
                        "sibling": level[sibling].hex(),
                        "side": "right" if idx % 2 == 0 else "left",
                    }
                )
            idx //= 2
        return path

    def verify(self, index, item, proof):
        current = leaf_hash(item)
        for step in proof:
            sibling = bytes.fromhex(step["sibling"])
            if step["side"] == "right":
                current = _hash_bytes(current + sibling)
            else:
                current = _hash_bytes(sibling + current)
        return current == self.root


def build_tree(items):
    return MerkleTree(items)


def diff_indices(left, right):
    """Leaf indices whose subtree hashes differ, pruning equal subtrees."""
    if left.root == right.root and len(left.items) == len(right.items):
        return []
    differing = set()
    leaf_total = max(len(left.items), len(right.items))
    stack = [(len(left.levels) - 1, 0)]
    while stack:
        level, pos = stack.pop()
        lh = (
            left.levels[level][pos]
            if level < len(left.levels) and pos < len(left.levels[level])
            else None
        )
        rh = (
            right.levels[level][pos]
            if level < len(right.levels) and pos < len(right.levels[level])
            else None
        )
        if lh == rh:
            continue
        if level == 0:
            differing.add(pos)
            continue
        stack.append((level - 1, pos * 2))
        stack.append((level - 1, pos * 2 + 1))
    return sorted(i for i in differing if i < leaf_total)


def sync_plan(local_items, remote_items):
    local = build_tree(local_items)
    remote = build_tree(remote_items)
    indices = diff_indices(local, remote)
    added, removed = [], []
    changed = []
    for i in indices:
        in_local = i < len(local.items)
        in_remote = i < len(remote.items)
        if in_local and in_remote:
            changed.append({"index": i, "local": local.items[i], "remote": remote.items[i]})
        elif in_remote:
            added.append(remote.items[i])
        elif in_local:
            removed.append(local.items[i])
    return {
        "local_root": local.root_hex(),
        "remote_root": remote.root_hex(),
        "equal": local.root == remote.root and local.items == remote.items,
        "added": added,
        "removed": removed,
        "changed": changed,
    }
