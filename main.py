import os
import sys
sys.setrecursionlimit(10000)

# Futoshiki solver: bitmask domains, queue-driven propagation
# (singleton elimination in row/column, inequality bound trimming
# through empty cells, hidden singles in each row/column),
# inequality-chain bounds seeding each domain, and search branching
# on the fewest-values cell (ties: most inequality neighbours).

PEERS = {}
UNITS = {}


def build(n):
    peers = []
    for r in range(n):
        for c in range(n):
            p = [r * n + cc for cc in range(n) if cc != c]
            p += [rr * n + c for rr in range(n) if rr != r]
            peers.append(p)
    PEERS[n] = peers
    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]
    UNITS[n] = units
    return peers


def solve_one(n, grid, ineq):
    peers = PEERS.get(n) or build(n)
    units = UNITS[n]
    m = n * n
    full = (1 << n) - 1
    greater = [[] for _ in range(m)]  # cells that must exceed i
    smaller = [[] for _ in range(m)]  # cells that must be below i
    for a, b in ineq:
        greater[a].append(b)
        smaller[b].append(a)
    degree = [len(greater[i]) + len(smaller[i]) for i in range(m)]

    # Longest inequality chain below/above each cell bounds its value:
    # a chain of L smaller cells forces value > L, likewise above.
    below = [-1] * m
    above = [-1] * m

    def chain(i, nxt, memo):
        v = memo[i]
        if v < 0:
            v = 0
            for j in nxt[i]:
                w = chain(j, nxt, memo) + 1
                if w > v:
                    v = w
            memo[i] = v
        return v

    masks = []
    for i, v in enumerate(grid):
        lo = chain(i, smaller, below)
        hi = n - 1 - chain(i, greater, above)
        mask = ((1 << (hi + 1)) - 1) ^ ((1 << lo) - 1)
        if v:
            mask &= 1 << (v - 1)
        masks.append(mask)

    def propagate(masks, queue):
        inq = [False] * m
        for i in queue:
            inq[i] = True
        head = 0
        while head < len(queue):
            i = queue[head]
            head += 1
            inq[i] = False
            mi = masks[i]
            if mi == 0:
                return False
            if mi & (mi - 1) == 0:
                for p in peers[i]:
                    mp = masks[p]
                    if mp & mi:
                        mp &= ~mi
                        if mp == 0:
                            return False
                        masks[p] = mp
                        if not inq[p]:
                            inq[p] = True
                            queue.append(p)
            lo = (mi & -mi).bit_length() - 1  # smallest value index
            hi = mi.bit_length() - 1          # largest value index
            # greater cells must exceed some value of i: drop <= lo
            keep = full ^ ((1 << (lo + 1)) - 1)
            for j in greater[i]:
                mj = masks[j]
                nj = mj & keep
                if nj != mj:
                    if nj == 0:
                        return False
                    masks[j] = nj
                    if not inq[j]:
                        inq[j] = True
                        queue.append(j)
            # smaller cells must be below some value of i: drop >= hi
            keep = (1 << hi) - 1
            for j in smaller[i]:
                mj = masks[j]
                nj = mj & keep
                if nj != mj:
                    if nj == 0:
                        return False
                    masks[j] = nj
                    if not inq[j]:
                        inq[j] = True
                        queue.append(j)
        return True

    def hidden_singles(masks):
        # A value with exactly one possible cell in a row/column goes
        # there. Returns list of newly settled cells, [] if none,
        # None on contradiction (a value with no cell).
        settled = []
        for unit in units:
            once = 0
            twice = 0
            singles = 0
            for i in unit:
                mi = masks[i]
                twice |= once & mi
                once |= mi
                if mi & (mi - 1) == 0:
                    singles |= mi
            if once != full:
                return None
            hidden = once & ~twice & ~singles
            while hidden:
                bit = hidden & -hidden
                hidden ^= bit
                for i in unit:
                    if masks[i] & bit:
                        if masks[i] != bit:
                            masks[i] = bit
                            settled.append(i)
                        break
        return settled

    def settle(masks, queue):
        while True:
            if not propagate(masks, queue):
                return False
            queue = hidden_singles(masks)
            if queue is None:
                return False
            if not queue:
                return True

    def search(masks):
        best = -1
        bestc = n + 1
        bestd = -1
        for i, mi in enumerate(masks):
            c = mi.bit_count()
            if 1 < c < bestc or (c == bestc and degree[i] > bestd):
                bestc = c
                bestd = degree[i]
                best = i
        if best < 0:
            return masks
        mi = masks[best]
        while mi:
            bit = mi & -mi
            mi ^= bit
            child = masks[:]
            child[best] = bit
            if settle(child, [best]):
                r = search(child)
                if r is not None:
                    return r
        return None

    if not settle(masks, list(range(m))):
        return None
    return search(masks)


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in os.listdir(indir):
        if f.endswith(".in"):
            name = f
            break
    with open(os.path.join(indir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        grid = nums[pos:pos + m]
        pos += m
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        masks = solve_one(n, grid, ineq)
        vals = [str(mi.bit_length()) for mi in masks]
        for r in range(n):
            out.append(" ".join(vals[r * n:(r + 1) * n]))
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
