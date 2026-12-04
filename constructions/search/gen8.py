"""Generate all graphs on 8 vertices up to isomorphism by extending the 7-vertex atlas graphs."""
import itertools, pickle, time
import networkx as nx
from networkx.generators.atlas import graph_atlas_g
from collections import defaultdict

def inv(adj, n):
    deg = [bin(a).count('1') for a in adj]
    tri = []
    for v in range(n):
        t = 0
        nb = [w for w in range(n) if (adj[v] >> w) & 1]
        for i in range(len(nb)):
            t += bin(adj[nb[i]] & adj[v]).count('1')
        tri.append(t // 2)
    key = tuple(sorted((deg[v], tri[v], tuple(sorted(deg[w] for w in range(n) if (adj[v] >> w) & 1))) for v in range(n)))
    return key

def to_nx(adj, n):
    G = nx.Graph(); G.add_nodes_from(range(n))
    for a in range(n):
        for b in range(a + 1, n):
            if (adj[a] >> b) & 1: G.add_edge(a, b)
    return G

t0 = time.time()
buckets = defaultdict(list)
count = 0
for G in graph_atlas_g():
    if G.number_of_nodes() != 7: continue
    base = [0] * 7
    for a, b in G.edges():
        base[a] |= 1 << b; base[b] |= 1 << a
    for mask in range(128):
        adj = list(base) + [mask]
        for v in range(7):
            if (mask >> v) & 1: adj[v] |= 1 << 7
        adj = tuple(adj)
        k = inv(adj, 8)
        H = to_nx(adj, 8)
        for (adj2, H2) in buckets[k]:
            if nx.is_isomorphic(H, H2):
                break
        else:
            buckets[k].append((adj, H))
            count += 1
print('graphs on 8 vertices:', count, 'time %.0fs' % (time.time() - t0))
out = [adj for k in buckets for (adj, H) in buckets[k]]
pickle.dump(out, open('graphs8.pkl', 'wb'))
