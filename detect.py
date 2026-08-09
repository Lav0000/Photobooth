import cv2
import json

img_path = r"d:\PhotoboothLocalhost\photobooth\assets\frames\frame_custom_4\template.png"
img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
h, w = img.shape

ret, thresh = cv2.threshold(img, 240, 255, cv2.THRESH_BINARY)
contours, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)

slots = []
for cnt in contours:
    bx, by, bw, bh = cv2.boundingRect(cnt)
    # The inner slots are about 180x110
    if 100 < bw < 300 and 50 < bh < 200:
        slots.append({'x': bx, 'y': by, 'w': bw, 'h': bh, 'fit': 'cover'})

slots.sort(key=lambda s: s['y'])

scale_x = 1920 / w
scale_y = 1080 / h

scaled_slots = []
for s in slots:
    scaled_slots.append({
        'x': int(s['x'] * scale_x),
        'y': int(s['y'] * scale_y),
        'w': int(s['w'] * scale_x),
        'h': int(s['h'] * scale_y),
        'fit': 'cover'
    })

manifest = {
    "canvas": {"w": 1920, "h": 1080},
    "slots": scaled_slots,
    "overlay": "template.png"
}

with open(r"d:\PhotoboothLocalhost\photobooth\assets\frames\frame_custom_4\manifest.json", "w") as f:
    json.dump(manifest, f, indent=2)

print(f"Detected {len(slots)} valid slots.")
