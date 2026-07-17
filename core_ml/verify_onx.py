import cv2
import random
import matplotlib.pyplot as plt
from pathlib import Path
from ultralytics import YOLO

dataset_test_dir = Path("./test/test") 

onnx_model_path = Path(r"runs\detect\YOLO_CropWeed_2Class\export\crop_weed_detector_fp16.onnx")

images_dir = dataset_test_dir / "images"
labels_dir = dataset_test_dir / "labels"

class_names = {0: "crop", 1: "weed"}
class_colors = {0: (0, 255, 0), 1: (0, 0, 255)} 



print("Loading ONNX model...")
model_onnx = YOLO(str(onnx_model_path), task="detect")

all_images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.jpeg")) + list(images_dir.glob("*.png"))
if len(all_images) < 10:
    print(f"Only found {len(all_images)} images. Sampling all available images.")
    sampled_images = all_images
else:
    sampled_images = random.sample(all_images, 10)


def draw_ground_truth(img_path, label_path):
    img = cv2.imread(str(img_path))
    if img is None:
        return None
    h, w, _ = img.shape
    if not label_path.exists():
        return img
    
    with open(label_path, "r") as f:
        for line in f.readlines():
            parts = line.strip().split()
            if len(parts) == 5:
                cls_id = int(parts[0])
                x_center, y_center, bbox_w, bbox_h = map(float, parts[1:])
                x1 = int((x_center - bbox_w / 2) * w)
                y1 = int((y_center - bbox_h / 2) * h)
                x2 = int((x_center + bbox_w / 2) * w)
                y2 = int((y_center + bbox_h / 2) * h)
                
                color = class_colors.get(cls_id, (255, 255, 255))
                label = class_names.get(cls_id, f"Class {cls_id}")
                
                cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
                cv2.putText(img, label, (x1, max(y1 - 10, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    return img



num_images = len(sampled_images)
fig, axes = plt.subplots(num_images, 2, figsize=(12, 5 * num_images))  # Dynamic row sizing

print(f"Initializing ONNX Inference across {num_images} sample dataset images...")

for idx, img_path in enumerate(sampled_images):
    label_path = labels_dir / f"{img_path.stem}.txt"
    
    gt_img = draw_ground_truth(img_path, label_path)
    if gt_img is not None:
        gt_rgb = cv2.cvtColor(gt_img, cv2.COLOR_BGR2RGB)
        axes[idx, 0].imshow(gt_rgb)
    axes[idx, 0].set_title(f"Row {idx+1}: Ground Truth ({img_path.name})", fontsize=10)
    axes[idx, 0].axis("off")
    
    results = model_onnx.predict(
        source=str(img_path),
        imgsz=640,
        conf=0.55,  
        iou=0.45,
        verbose=False
    )
    
    pred_img = results[0].plot(labels=True, boxes=True)
    pred_rgb = cv2.cvtColor(pred_img, cv2.COLOR_BGR2RGB)
    axes[idx, 1].imshow(pred_rgb)
    axes[idx, 1].set_title(f"Row {idx+1}: ONNX FP16 Engine (Conf >= 0.55)", fontsize=10)
    axes[idx, 1].axis("off")

plt.tight_layout()

output_visual_path = "./onnx_vs_ground_truth_grid.jpg"
plt.savefig(output_visual_path, bbox_inches='tight', dpi=150)
print(f"Analysis Complete! The performance grid has been saved to: {output_visual_path}")