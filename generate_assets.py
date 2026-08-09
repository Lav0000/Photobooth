import os
import json
from PIL import Image

def create_placeholder(slots, cols, rows, spacing, folder):
    os.makedirs(folder, exist_ok=True)
    canvas_w, canvas_h = 1920, 1080
    
    # Calculate sizes
    slot_w = (canvas_w - (cols + 1) * spacing) // cols
    slot_h = (canvas_h - (rows + 1) * spacing) // rows
    
    manifest_slots = []
    
    for r in range(rows):
        for c in range(cols):
            if len(manifest_slots) >= slots:
                break
                
            x = spacing + c * (slot_w + spacing)
            y = spacing + r * (slot_h + spacing)
            
            manifest_slots.append({
                "x": x,
                "y": y,
                "w": slot_w,
                "h": slot_h,
                "fit": "cover"
            })
            
    manifest = {
        "canvas": {"w": canvas_w, "h": canvas_h},
        "slots": manifest_slots,
        "overlay": "template.png"
    }
    
    with open(os.path.join(folder, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        
    # Create a simple transparent overlay
    overlay = Image.new('RGBA', (canvas_w, canvas_h), (255, 255, 255, 0))
    # Add some border or color around slots maybe?
    # Simple fully transparent overlay for now
    overlay.save(os.path.join(folder, "template.png"))

def main():
    base = r"d:\PhotoboothLocalhost\photobooth\assets\frames"
    create_placeholder(4, 2, 2, 50, os.path.join(base, "placeholder_4"))
    create_placeholder(6, 3, 2, 50, os.path.join(base, "placeholder_6"))
    create_placeholder(8, 4, 2, 50, os.path.join(base, "placeholder_8"))
    print("Assets generated.")

if __name__ == "__main__":
    main()
