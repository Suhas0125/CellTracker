import numpy as np
a = np.loadtxt("data/Fluo-N2DL-HeLa/01_GT/TRA/man_track.txt", dtype=int)
print("GT tracks", len(a), "| daughters", int((a[:, 3] > 0).sum()), "| divisions", len(set(a[a[:, 3] > 0, 3])))