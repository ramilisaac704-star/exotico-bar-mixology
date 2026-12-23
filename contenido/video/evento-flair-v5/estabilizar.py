"""Estabilizador tipo gimbal para las tomas en primera persona (Ray-Ban Meta de Ramil).

    python estabilizar.py origen.mov entrada duracion zoom cx cy salida.mp4 [sigma] [hlg]

- Sigue el movimiento de la imagen con flujo óptico (traslación + giro) y suaviza la trayectoria
  de la cámara con un filtro gaussiano (sigma en fotogramas).
- Recorta 9:16 directamente del original a 1080 × 1920 en un solo remuestreo.
- **Nunca deja bordes negros**: si una corrección sacaría el recorte fuera del fotograma, se reduce
  solo lo necesario, y esa reducción también se suaviza.
- Las gafas graban en HLG: se pasa a SDR al leer (igual que planos.py).
- Es estabilización clásica por geometría: no inventa imagen ni usa IA.
"""
import subprocess
import sys

import cv2
import numpy as np

FPS = 30
OW, OH = 1080, 1920
PAD = 1.0  # segundos de contexto a cada lado para suavizar
HLG = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
       "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def leer(src, t0, dur, hlg):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True)
    w, h = map(int, r.stdout.strip().split(",")[:2])
    vf = (HLG + "," if hlg else "") + f"fps={FPS}"
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", src,
                        "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    n = len(p.stdout) // (w * h * 3)
    return np.frombuffer(p.stdout[: n * w * h * 3], np.uint8).reshape(n, h, w, 3), w, h


def movimiento(frames, esc=4):
    """(dx, dy, da) entre fotogramas consecutivos, en píxeles del original."""
    out = [(0.0, 0.0, 0.0)]
    peq = lambda f: cv2.cvtColor(cv2.resize(f, None, fx=1 / esc, fy=1 / esc, interpolation=cv2.INTER_AREA),
                                 cv2.COLOR_BGR2GRAY)
    prev = peq(frames[0])
    for f in frames[1:]:
        g = peq(f)
        pts = cv2.goodFeaturesToTrack(prev, maxCorners=400, qualityLevel=0.01, minDistance=6, blockSize=5)
        d = (0.0, 0.0, 0.0)
        if pts is not None and len(pts) >= 12:
            nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, pts, None, winSize=(21, 21), maxLevel=3)
            ok = st.ravel() == 1
            if ok.sum() >= 10:
                m, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if m is not None and inl is not None and inl.sum() >= 8:
                    d = (m[0, 2] * esc, m[1, 2] * esc, float(np.arctan2(m[1, 0], m[0, 0])))
        out.append(d)
        prev = g
    return np.array(out)


def gauss(x, s):
    if s <= 0:
        return x.copy()
    r = int(3 * s)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    return np.convolve(np.pad(x, (r, r), mode="edge"), k, mode="valid")


def matriz(w, h, z, cx, cy, c, k):
    """Afín del fotograma original a la salida 1080x1920 con la corrección c escalada por k."""
    ch = h / z
    cw = ch * 9 / 16
    if cw > w:
        cw = w / z
        ch = cw * 16 / 9
    px = min(max(cx * w, cw / 2), w - cw / 2)
    py = min(max(cy * h, ch / 2), h - ch / 2)
    R = cv2.getRotationMatrix2D((px, py), np.degrees(c[2] * k), 1.0)
    R[0, 2] += c[0] * k
    R[1, 2] += c[1] * k
    s = OW / cw
    A = np.array([[s, 0, -(px - cw / 2) * s], [0, s, -(py - ch / 2) * s]])
    return A @ np.vstack([R, [0, 0, 1]])


def dentro(M, w, h):
    Mi = cv2.invertAffineTransform(M)
    esq = np.array([[0, 0, 1], [OW, 0, 1], [0, OH, 1], [OW, OH, 1]], float)
    p = esq @ Mi.T
    return (p[:, 0] >= 0).all() and (p[:, 0] <= w - 1).all() and (p[:, 1] >= 0).all() and (p[:, 1] <= h - 1).all()


def estabilizar(src, ent, dur, z, cx, cy, out, sigma=12.0, hlg=True):
    a = max(0.0, ent - PAD)
    frames, w, h = leer(src, a, dur + (ent - a) + PAD, hlg)
    i0 = int(round((ent - a) * FPS))
    n = int(round(dur * FPS))
    tray = np.cumsum(movimiento(frames), axis=0)
    suave = np.stack([gauss(tray[:, j], sigma) for j in range(3)], axis=1)
    corr = suave - tray
    ks = np.ones(len(frames))                 # mayor fracción de la corrección que no deja bordes
    for i in range(len(frames)):
        if dentro(matriz(w, h, z, cx, cy, corr[i], 1.0), w, h):
            continue
        lo, hi = 0.0, 1.0
        for _ in range(12):
            mid = (lo + hi) / 2
            if dentro(matriz(w, h, z, cx, cy, corr[i], mid), w, h):
                lo = mid
            else:
                hi = mid
        ks[i] = lo
    r = 8                                     # mínimo móvil y gaussiana, sin superar nunca el límite
    kmin = np.array([ks[max(0, i - r): i + r + 1].min() for i in range(len(ks))])
    ksu = np.minimum(gauss(kmin, 4), ks)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "10",
                            "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    usados = []
    for i in range(i0, min(i0 + n, len(frames))):
        o = cv2.warpAffine(frames[i], matriz(w, h, z, cx, cy, corr[i], ksu[i]), (OW, OH),
                           flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        enc.stdin.write(o.tobytes())
        usados.append(ksu[i])
    enc.stdin.close()
    enc.wait()
    return len(usados), float(np.mean(usados)) if usados else 0.0


if __name__ == "__main__":
    a = sys.argv
    n, k = estabilizar(a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5]), float(a[6]), a[7],
                       float(a[8]) if len(a) > 8 else 12.0, (a[9] != "0") if len(a) > 9 else True)
    print(f"estabilizado {a[7]}: {n} fotogramas, corrección media {k:.2f}")
