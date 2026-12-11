"""Consistent hashing + replication simulation (local lab, stdlib only).
Models: hash ring with virtual nodes, key placement, replica sets,
node join/leave key movement, and quorum read/write availability math.
Not a production distributed system."""
import hashlib, bisect
from math import comb

def h(key): return int(hashlib.md5(key.encode()).hexdigest(), 16)

class HashRing:
    def __init__(self, nodes=(), vnodes=100):
        self.vnodes, self.ring, self.sorted = vnodes, {}, []
        for n in nodes: self.add(n)
    def add(self, node):
        for i in range(self.vnodes):
            self.ring[h(f"{node}#{i}")] = node
        self.sorted = sorted(self.ring)
    def remove(self, node):
        self.ring = {k: v for k, v in self.ring.items() if v != node}
        self.sorted = sorted(self.ring)
    def owner(self, key):
        i = bisect.bisect(self.sorted, h(key)) % len(self.sorted)
        return self.ring[self.sorted[i]]
    def replicas(self, key, n=3):
        out, i = [], bisect.bisect(self.sorted, h(key)) % len(self.sorted)
        while len(out) < min(n, len(set(self.ring.values()))):
            node = self.ring[self.sorted[i % len(self.sorted)]]
            if node not in out: out.append(node)
            i += 1
        return out

def moved_fraction(keys, before, after):
    return sum(before.owner(k) != after.owner(k) for k in keys) / len(keys)

def quorum_available(n, quorum, p_up):
    """P(at least `quorum` of n replicas up), independent failures."""
    return sum(comb(n, k) * p_up**k * (1-p_up)**(n-k) for k in range(quorum, n+1))

if __name__ == "__main__":
    keys = [f"key-{i}" for i in range(5000)]
    ring = HashRing(["node-a", "node-b", "node-c", "node-d"])
    from collections import Counter
    print("distribution:", Counter(ring.owner(k) for k in keys))
    print("replicas key-1:", ring.replicas("key-1"))
    grown = HashRing(["node-a", "node-b", "node-c", "node-d", "node-e"])
    print(f"keys moved on 4->5 nodes: {moved_fraction(keys, ring, grown):.1%} (ideal ~20%)")
    print(f"quorum 2/3 availability @99% node uptime: {quorum_available(3,2,0.99):.5%}")
