from itertools import product
from collections import Counter

def bits(n):
    return product((0, 1), repeat=n)

def evolve(x, rule, t):
    for _ in range(t):
        x = tuple((rule >> (4*x[i-1] + 2*x[i] + x[(i+1)%len(x)])) & 1
                  for i in range(len(x)))
    return x

for r in (90, 102, 170):
    tensor = []
    transformed = Counter()
    for x in bits(3):
        y = evolve(x, r, 1)
        tensor.append(tuple(zip(x, y)))
        z = tuple(a ^ b for a, b in zip(x, y))
        if r == 90:
            assert z == (sum(x) % 2,) * 3
            for b in bits(3):
                phase = sum(i*j for i,j in zip(x,b)) + b[0]*z[0]
                transformed[tuple(zip(b,z))] += (-1)**phase
        else:
            assert (z if r == 102 else y) == x[1:] + x[:1]
    if r == 90:
        assert {k:v for k,v in transformed.items() if v} == {
            (q,q,q):4 for q in bits(2)}
    for i in range(3):
        rows = [{a[:i]+a[i+1:] for a in tensor if a[i] == q} for q in bits(2)]
        assert all(len(a & b) == 2*(j == k)
                   for j,a in enumerate(rows) for k,b in enumerate(rows))

for t in (1, 2, 4):
    outputs = Counter()
    for x in bits(3*t):
        a, b = (evolve(x, rule, t) for rule in (90, 102))
        assert a == b[t:] + b[:t]
        assert all(a[i] == x[i-t] ^ x[(i+t)%len(x)] for i in range(len(x)))
        outputs[a] += 1
    assert len(outputs) == 2**(2*t) and set(outputs.values()) == {2**t}
print("All seed checks passed.")
