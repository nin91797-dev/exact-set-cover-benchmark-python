import sys
sys.setrecursionlimit(10000)

def solve_one(U, sets):
    full = (1 << U) - 1
    # dedupe, drop empty
    sets = list({s for s in sets if s})
    union = 0
    for s in sets: union |= s
    if union != full:
        return -1
    # drop dominated sets (subset of another)
    sets.sort(key=lambda s: -bin(s).count('1'))
    kept = []
    for s in sets:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    sets = kept
    # greedy upper bound
    def greedy(uncovered, avail):
        cnt = 0
        while uncovered:
            best = max(avail, key=lambda s: bin(s & uncovered).count('1'))
            gain = bin(best & uncovered).count('1')
            if gain == 0:
                return 10**9
            uncovered &= ~best
            cnt += 1
        return cnt
    best = [greedy(full, sets)]
    # element -> sets covering it
    cover = [[] for _ in range(U)]
    for s in sets:
        m = s
        while m:
            b = m & -m
            cover[b.bit_length()-1].append(s)
            m ^= b
    maxsize = max(bin(s).count('1') for s in sets)
    # order sets in cover lists by size desc
    for c in cover:
        c.sort(key=lambda s: -bin(s).count('1'))

    def lower_bound(uncovered):
        # packing bound: greedily pick elements no single set covers two of
        # approximate via: count / maxsize, and disjoint-element packing
        cnt = bin(uncovered).count('1')
        lb = (cnt + maxsize - 1) // maxsize
        # packing
        blocked = 0
        pack = 0
        m = uncovered
        while m:
            b = m & -m
            e = b.bit_length()-1
            m ^= b
            if blocked >> e & 1:
                continue
            pack += 1
            # block all elements sharing a set with e
            for s in cover[e]:
                blocked |= s
        return max(lb, pack)

    def dfs(uncovered, chosen):
        if not uncovered:
            if chosen < best[0]:
                best[0] = chosen
            return
        if chosen + lower_bound(uncovered) >= best[0]:
            return
        # branch on uncovered element with fewest covering sets (that add gain)
        m = uncovered
        pick_opts = None
        while m:
            b = m & -m
            e = b.bit_length()-1
            m ^= b
            opts = cover[e]
            if pick_opts is None or len(opts) < len(pick_opts):
                pick_opts = opts
                if len(opts) <= 2:
                    break
        for s in pick_opts:
            dfs(uncovered & ~s, chosen + 1)
    dfs(full, 0)
    return best[0]

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    idx = 1
    # use index pointer for speed
    pos = 1
    n = len(data)
    for _ in range(t):
        if pos >= n: break
        U = data[pos]; M = data[pos+1]; pos += 2
        sets = []
        for _ in range(M):
            k = data[pos]; pos += 1
            mask = 0
            for _ in range(k):
                mask |= 1 << data[pos]; pos += 1
            sets.append(mask)
        out.append(str(solve_one(U, sets)))
    sys.stdout.write("\n".join(out))

if __name__ == "__main__":
    main()
