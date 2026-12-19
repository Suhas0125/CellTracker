import numpy as np

def make_scenario(name, n=40, seed=0):
    """Return truth {id:{frame:(x,y)}} and dets [array(N,2) per frame, shuffled, no IDs]."""
    rng = np.random.default_rng(seed)
    truth, miss = {}, set()
    if name == "far":
        for i in range(3):
            truth[i] = {f: (20 + 60*i + f*0.5, 20 + 60*i) for f in range(n)}
    elif name == "crossing":
        truth[0] = {f: (20 + 4*f, 20 + 4*f) for f in range(n)}
        truth[1] = {f: (20 + 4*f, 180 - 4*f) for f in range(n)}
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
    dets = []
    for f in range(n):
        pts = [np.array(t[f]) + rng.normal(0, 0.5, 2)
               for i, t in truth.items() if f in t and (i, f) not in miss]
        rng.shuffle(pts)
        dets.append(np.array(pts).reshape(-1, 2))
    return truth, dets