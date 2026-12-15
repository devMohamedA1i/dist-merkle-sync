# dist-merkle-sync

Merkle tree builder and diff protocol minimizing bandwidth for replica reconciliation, with inclusion proofs. Written in Python for distributed systems, queues, and resilience, it runs locally and its test suite is fully testable offline.

## Problem

Replicas reconcile by comparing trees: equal subtree hashes prune whole ranges, so sync plans only name the leaves that actually differ.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Print a file's Merkle root:

```bash
dist-merkle-sync root items.txt --json
```

3. Compute a sync plan between replicas:

```bash
dist-merkle-sync diff local.txt remote.txt --json
```

## Architecture

Leaves are SHA-256 of item strings; odd nodes duplicate the last hash (Bitcoin-style). Diff walks levels top-down pruning equal hashes, then classifies differing indices as added/removed/changed. Proofs chain sibling hashes to the root.

## Usage

```python
from dist_merkle_sync import build_tree

tree = build_tree(["a", "b", "c"])
print(tree.verify(1, "b", tree.proof(1)))
```

CLI commands: `root FILE [--json]` and `diff LOCAL REMOTE [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
