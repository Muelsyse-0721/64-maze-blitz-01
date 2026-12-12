import os

# Maps maze bytes to ASCII '0'/'1' for building a bitmask with int(..., 2):
# open cells ('.', 'S', 'E') become 1 bits, walls and row-end LFs 0 bits.
_TABLE = bytes(49 if i in (46, 83, 69) else 48 for i in range(256))


def _bits(data, start, end, r, w):
    """Bidirectional BFS over Python-int bitmasks, one bit per cell.

    Each layer expands with a few big-int shifts/ands in C, which beats
    per-cell Python loops on open grids. Returns the answer, or None to
    fall back to the cell search when the maze turns out to be a long
    corridor (tiny frontiers, or very many layers), where bitmask
    layers would cost more than visiting the cells.
    """
    total = (r + 2) * w
    open_mask = int(b"0" * w + data[start:end].translate(_TABLE) + b"0" * w, 2)
    s = data.find(b"S", start, end) - start + w
    e = data.find(b"E", start, end) - start + w
    # Bit position counts from the left of the padded grid, so moving
    # right/down shifts the bit down and left/up shifts it up. The LF
    # at each row end is a 0 bit, so rows never wrap into each other.
    fa = 1 << (total - 1 - s)
    fb = 1 << (total - 1 - e)
    va = fa  # cells reached from S
    vb = fb  # cells reached from E
    avail_a = open_mask ^ va
    avail_b = open_mask ^ vb
    la = [fa]  # la[d] = cells at depth d from S, for totalling a meeting
    lb = [fb]
    da = db = 0
    ca = cb = 1  # frontier sizes, to expand the smaller one
    while fa and fb:
        if ca <= cb:
            nf = ((fa << 1) | (fa >> 1) | (fa << w) | (fa >> w)) & avail_a
            da += 1
            meet = nf & vb
            if meet:
                bit = meet & -meet
                for d in range(db, -1, -1):
                    if lb[d] & bit:
                        return da + d
            va |= nf
            avail_a ^= nf
            fa = nf
            ca = nf.bit_count()
            la.append(nf)
        else:
            nf = ((fb << 1) | (fb >> 1) | (fb << w) | (fb >> w)) & avail_b
            db += 1
            meet = nf & va
            if meet:
                bit = meet & -meet
                for d in range(da, -1, -1):
                    if la[d] & bit:
                        return db + d
            vb |= nf
            avail_b ^= nf
            fb = nf
            cb = nf.bit_count()
            lb.append(nf)
        layers = da + db
        if layers == 40 and ca < 10 and cb < 10:
            return None
        if layers > 600:
            return None
    return -1


def _cells(data, start, end, w):
    """Bidirectional BFS over a flat padded bytearray grid.

    Open cells are b'.' (46); walls, row-end LFs and visited cells are
    anything else. Cells reached from S are marked b'S' (83), from E
    b'E' (69), which is also how S and E themselves start out, so one
    byte comparison per neighbour tells open / meeting / blocked.
    """
    g = bytearray(b"\n" * w + data[start:end] + b"\n" * w)
    s = data.find(b"S", start, end) - start + w
    e = data.find(b"E", start, end) - start + w
    # dist[i] = depth+1 for cells reached from S, -(depth+1) for cells
    # reached from E, 0 otherwise. Only read when the searches meet.
    dist = [0] * len(g)
    dist[s] = 1
    dist[e] = -1
    fa = [s]  # frontier from S, all at depth da
    fb = [e]  # frontier from E, all at depth db
    da = 0
    db = 0
    # Expand whichever frontier is smaller. The first time a search
    # generates a cell the other already reached, depth+1+other_depth
    # is the shortest path: any shorter path would contain a cell
    # reached by both, caught when the second search generated it.
    while fa and fb:
        if len(fa) <= len(fb):
            nf = []
            ap = nf.append
            dv = da + 2
            for cell in fa:
                n = cell - 1
                v = g[n]
                if v == 46:
                    g[n] = 83
                    dist[n] = dv
                    ap(n)
                elif v == 69:
                    return da - dist[n]
                n = cell + 1
                v = g[n]
                if v == 46:
                    g[n] = 83
                    dist[n] = dv
                    ap(n)
                elif v == 69:
                    return da - dist[n]
                n = cell - w
                v = g[n]
                if v == 46:
                    g[n] = 83
                    dist[n] = dv
                    ap(n)
                elif v == 69:
                    return da - dist[n]
                n = cell + w
                v = g[n]
                if v == 46:
                    g[n] = 83
                    dist[n] = dv
                    ap(n)
                elif v == 69:
                    return da - dist[n]
            fa = nf
            da += 1
        else:
            nf = []
            ap = nf.append
            dv = -db - 2
            for cell in fb:
                n = cell - 1
                v = g[n]
                if v == 46:
                    g[n] = 69
                    dist[n] = dv
                    ap(n)
                elif v == 83:
                    return db + dist[n]
                n = cell + 1
                v = g[n]
                if v == 46:
                    g[n] = 69
                    dist[n] = dv
                    ap(n)
                elif v == 83:
                    return db + dist[n]
                n = cell - w
                v = g[n]
                if v == 46:
                    g[n] = 69
                    dist[n] = dv
                    ap(n)
                elif v == 83:
                    return db + dist[n]
                n = cell + w
                v = g[n]
                if v == 46:
                    g[n] = 69
                    dist[n] = dv
                    ap(n)
                elif v == 83:
                    return db + dist[n]
            fb = nf
            db += 1
    return -1


def solve(data):
    # The format is strict: "T\n", then per maze "R C\n" and R rows of
    # C chars, each row ending with LF.
    nl = data.find(b"\n")
    t = int(data[:nl])
    pos = nl + 1
    out = []
    for _ in range(t):
        sp = data.find(b" ", pos)
        nl = data.find(b"\n", sp)
        r = int(data[pos:sp])
        c = int(data[sp + 1:nl])
        start = nl + 1
        w = c + 1  # row stride; the LF at each row end acts as a wall
        end = start + r * w
        pos = end
        ans = None
        # Mostly-open mazes go to the bitmask search, dense-walled
        # ones (corridor mazes) straight to the cell search.
        if r * c >= 400 and data.count(b".", start, end) * 5 >= r * c * 3:
            ans = _bits(data, start, end, r, w)
        if ans is None:
            ans = _cells(data, start, end, w)
        out.append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main():
    indir = os.getenv("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.getenv("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(indir)
    except OSError:
        names = []
    name = None
    for n in names:
        if n.endswith(".in"):
            name = n
            break
    if name is None:
        # No input file (e.g. the listing's sample check): use stdio.
        data = b""
        while True:
            chunk = os.read(0, 1 << 22)
            if not chunk:
                break
            data += chunk
        if data:
            os.write(1, solve(data))
        return
    with open(indir + "/" + name, "rb") as f:
        data = f.read()
    with open(outdir + "/" + name[:-2] + "out", "wb") as f:
        f.write(solve(data))


main()
