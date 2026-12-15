import cv2, sys, numpy as np
# usage: zoomclip.py in.mp4 out_frames_dir Z cx cy
src, outdir, Z, cx, cy = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
import os; os.makedirs(outdir, exist_ok=True)
cap = cv2.VideoCapture(src); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    h, w = f.shape[:2]; t = i / max(1, n - 1); e = t*t*(3-2*t)
    z = 1 + (Z - 1) * e
    # keep the door point fixed toward center: affine scale about (cx,cy)
    px, py = cx*w, cy*h
    M = np.float32([[z, 0, w/2 - z*px + (px - w/2)*(1-e*0)], [0, z, h/2 - z*py + (py - h/2)]])
    # simpler: scale about the door point so it stays put
    M = np.float32([[z, 0, px - z*px], [0, z, py - z*py]])
    g = cv2.warpAffine(f, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f"{outdir}/{i:04d}.jpg", g, [cv2.IMWRITE_JPEG_QUALITY, 95]); i += 1
print(i)
