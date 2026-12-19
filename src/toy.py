import numpy as np

def make_scenario(name, n=40, seed=0, features=False):
    rng = np.random.default_rng(seed); rng2 = np.random.default_rng(seed + 1)
    truth, miss = {}, set()
    if name == "far":
        for i in range(3):
            truth[i] = {f: (20 + 60*i + f*0.5, 20 + 60*i) for f in range(n)}
    elif name == "crossing":
        truth[0] = {f: (20 + 4*f, 20 + 4*f) for f in range(n)}
        truth[1] = {f: (24 + 4*f, 180 - 4*f) for f in range(n)}
    elif name == "gap":
        truth[0] = {f: (20 + 4*f, 100) for f in range(n)}
        truth[1] = {f: (20 + 4*f, 112) for f in range(n)}
        miss = {(0, f) for f in range(15, 20)}
    elif name == "crowd":
        for i in range(30):
            p = rng.uniform(0, 200, 2); t = {}
            for f in range(n):
                p = p + rng.normal(0, 3, 2); t[f] = tuple(p)
            truth[i] = t
        miss = {(i, f) for i in range(30) for f in range(n) if rng.random() < 0.05}
    attrs = {i: (rng2.uniform(60, 160), rng2.uniform(0.3, 0.9)) for i in truth}
    if name == "crossing":
        attrs = {0: (80, 0.4), 1: (140, 0.8)}
    dets = []
    for f in range(n):
        rows = []
        for i, t in truth.items():
            if f in t and (i, f) not in miss:
                x, y = np.array(t[f]) + rng.normal(0, 0.5, 2)
                a, b = attrs[i]
                rows.append(np.array([x, y, a * (1 + rng2.normal(0, 0.08)), b + rng2.normal(0, 0.03)]))
        rng.shuffle(rows)
        arr = np.array(rows).reshape(-1, 4)
        dets.append(arr if features else arr[:, :2])
    return truth, dets