"""Find tatami layouts (1x2 mats) for a WxH tile area with no point where four mats meet."""
import sys


def solutions(W, H, limit=50000):
    grid = [[-1] * W for _ in range(H)]
    out = []
    mats = []

    def ok_point(x, y):
        # interior grid point (x,y) between cells (x-1,y-1),(x,y-1),(x-1,y),(x,y)
        ids = {grid[y - 1][x - 1], grid[y - 1][x], grid[y][x - 1], grid[y][x]}
        return -1 in ids or len(ids) < 4

    def rec(k):
        if len(out) >= limit:
            return
        # first empty cell
        for idx in range(W * H):
            y, x = divmod(idx, W)
            if grid[y][x] == -1:
                break
        else:
            out.append([row[:] for row in grid]); return
        for (dx, dy, kind) in ((1, 0, 'H'), (0, 1, 'V')):
            x2, y2 = x + dx, y + dy
            if x2 < W and y2 < H and grid[y2][x2] == -1:
                grid[y][x] = grid[y2][x2] = k
                mats.append(kind)
                pts = [(px, py) for px in range(max(1, x), min(W, x2 + 2)) for py in range(max(1, y), min(H, y2 + 2))]
                if all(ok_point(px, py) for px, py in pts):
                    rec(k + 1)
                mats.pop()
                grid[y][x] = grid[y2][x2] = -1
    rec(0)
    return out


def to_tiles(sol):
    H, W = len(sol), len(sol[0])
    t = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            m = sol[y][x]
            if x + 1 < W and sol[y][x + 1] == m: t[y][x] = 'H_L'
            elif x > 0 and sol[y][x - 1] == m: t[y][x] = 'H_R'
            elif y + 1 < H and sol[y + 1][x] == m: t[y][x] = 'V_T'
            else: t[y][x] = 'V_B'
    return t


def score(sol):
    """prefer left-right mirror symmetry of the mat orientation pattern + some vertical mats"""
    t = to_tiles(sol)
    H, W = len(t), len(t[0])
    sym = 0
    for y in range(H):
        for x in range(W // 2):
            a, b = t[y][x], t[y][W - 1 - x]
            mirror = {'H_L': 'H_R', 'H_R': 'H_L', 'V_T': 'V_T', 'V_B': 'V_B'}[a]
            sym += (mirror == b)
    nv = sum(1 for r in t for c in r if c[0] == 'V')
    return sym * 10 + min(nv, 8)


if __name__ == '__main__':
    W, H = int(sys.argv[1]), int(sys.argv[2])
    sols = solutions(W, H)
    best = sorted(sols, key=score, reverse=True)[:3]
    print(len(sols), 'solutions')
    for s in best:
        for row in to_tiles(s):
            print(' '.join(f'{c:4}' for c in row))
        print(score(s))
