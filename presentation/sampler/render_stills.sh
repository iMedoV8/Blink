#!/bin/sh
# Draw the twelve sampler stills (1600x900, 2x) with headless Chrome. Run from presentation/sampler.
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p stills
for look in night aurora paper; do for theme in dark light; do for slide in title mixture; do
  "$CH" --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --allow-file-access-from-files \
    --hide-scrollbars --window-size=1600,900 --force-device-scale-factor=2 --virtual-time-budget=4000 \
    --screenshot="stills/$look-$theme-$slide.png" \
    "file://$PWD/index.html?look=$look&theme=$theme&slide=$slide&still" >/dev/null 2>&1
done; done; done
# Shrink to 1600x900 JPEGs and add the contact sheet (rows: night, aurora, paper; columns: dark title,
# dark mixture, light title, light mixture). Needs the project's .venv (OpenCV).
../../.venv/bin/python -I - <<'PY'
import cv2, glob, os, numpy as np
for p in glob.glob('stills/*.png'):
    im = cv2.resize(cv2.imread(p), (1600, 900), interpolation=cv2.INTER_AREA)
    cv2.imwrite(p[:-4] + '.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 88]); os.remove(p)
rows = [np.hstack([cv2.resize(cv2.imread(f'stills/{l}-{t}-{s}.jpg'), (800, 450)) for t in ('dark', 'light') for s in ('title', 'mixture')]) for l in ('night', 'aurora', 'paper')]
cv2.imwrite('stills/sheet.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
PY
ls stills
