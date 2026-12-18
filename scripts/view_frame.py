import tifffile, numpy as np, matplotlib.pyplot as plt
img = tifffile.imread("data/Fluo-N2DL-HeLa/01/t000.tif")
print(img.shape, img.dtype, img.min(), img.max())
v = (img - img.min()) / (np.ptp(img) + 1e-9)
plt.imshow(v ** 0.5, cmap="gray"); plt.show()