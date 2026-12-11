import os


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()

    # Fast exact integer parsing. The input format is plain decimal
    # integers separated by single spaces and LFs, so for large inputs
    # turning separators into commas lets the C JSON scanner parse the
    # whole file as one list of ints (exact at any magnitude, unlike
    # float). Small inputs skip the json import and use map(int, ...).
    if len(data) > 700000:
        from json import loads

        table = bytes.maketrans(b" \n", b",,")
        a = loads(b"[" + data.translate(table).rstrip(b",") + b"]")
    else:
        a = list(map(int, data.split()))
    n = a[0]
    m = a[1]

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        # A short file per edge hints at tiny weights; confirm with max()
        # and bucket edges by weight instead of sorting when that holds.
        buckets = None
        if len(data) <= 14 * m:
            ws = a[4::3]
            mx = max(ws)
            if mx <= 1024:
                buckets = [[] for _ in range(mx + 1)]
        if buckets is not None:
            for u, v, w in zip(a[2::3], a[3::3], ws):
                buckets[w].append(u << 16 | v)
            for w, bucket in enumerate(buckets):
                for e in bucket:
                    u = e >> 16
                    v = e & 65535
                    pu = parent[u]
                    pv = parent[v]
                    if pu == pv:
                        continue
                    ru = u
                    while pu != ru:
                        parent[ru] = parent[pu]
                        ru = pu
                        pu = parent[ru]
                    rv = v
                    while pv != rv:
                        parent[rv] = parent[pv]
                        rv = pv
                        pv = parent[rv]
                    if ru != rv:
                        if size[ru] < size[rv]:
                            ru, rv = rv, ru
                        parent[rv] = ru
                        size[ru] += size[rv]
                        total += w
                        taken += 1
                        if taken == need:
                            break
                if taken == need:
                    break
        else:
            # Pack each edge into one int (w, u, v); n <= 50000 < 65536,
            # so sorting the ints sorts by weight. Exact integer weights
            # up to 2^62 - 1 keep their full precision in the high bits.
            it = iter(a)
            next(it)
            next(it)
            edges = [w << 32 | u << 16 | v for u, v, w in zip(it, it, it)]
            edges.sort()
            for e in edges:
                u = e >> 16 & 65535
                v = e & 65535
                pu = parent[u]
                pv = parent[v]
                if pu == pv:
                    continue
                ru = u
                while pu != ru:
                    parent[ru] = parent[pu]
                    ru = pu
                    pu = parent[ru]
                rv = v
                while pv != rv:
                    parent[rv] = parent[pv]
                    rv = pv
                    pv = parent[rv]
                if ru != rv:
                    if size[ru] < size[rv]:
                        ru, rv = rv, ru
                    parent[rv] = ru
                    size[ru] += size[rv]
                    total += e >> 32
                    taken += 1
                    if taken == need:
                        break
        ans = total if taken == need else -1

    try:
        out = open("/output/" + name[:-2] + "out", "w")
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        out = open("/output/" + name[:-2] + "out", "w")
    out.write(str(ans) + "\n")
    out.close()


main()
