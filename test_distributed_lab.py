from distributed_lab import HashRing, moved_fraction, quorum_available
KEYS = [f"key-{i}" for i in range(5000)]
def test_deterministic_owner():
    r = HashRing(["a","b","c"]); assert r.owner("x") == r.owner("x") in {"a","b","c"}
def test_replicas_distinct():
    r = HashRing(["a","b","c","d"]); reps = r.replicas("key-1", 3)
    assert len(reps) == 3 and len(set(reps)) == 3
def test_balance_roughly_even():
    from collections import Counter
    c = Counter(HashRing(["a","b","c","d"]).owner(k) for k in KEYS)
    assert all(0.15 < v/len(KEYS) < 0.35 for v in c.values()), c
def test_join_moves_minority():
    before = HashRing(["a","b","c","d"]); after = HashRing(["a","b","c","d","e"])
    assert 0.05 < moved_fraction(KEYS, before, after) < 0.4
def test_remove_remaps_only_that_node():
    r = HashRing(["a","b","c"]); owners = {k: r.owner(k) for k in KEYS}
    r.remove("b")
    assert all(r.owner(k) == o for k, o in owners.items() if o != "b")
def test_quorum_math():
    assert abs(quorum_available(3, 2, 0.99) - 0.999702) < 1e-6
    assert quorum_available(3, 3, 0.99) < quorum_available(3, 2, 0.99)
