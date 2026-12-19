import time
from src.data_ctc import detect_all_feat
from src.detect.classic import ClassicDetector

for w in [1, 2, 4, 8]:
    t = time.perf_counter()
    detect_all_feat("data/Fluo-N2DL-HeLa/01", ClassicDetector(), workers=w)
    print(f"workers {w}: {time.perf_counter() - t:.1f} s")