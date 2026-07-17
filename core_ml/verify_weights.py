import cv2
import matplotlib.pyplot as plt
from pathlib import Path
from ultralytics import YOLO

def load_pt_model(model_path):
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Model weights not found at: {path}")
    return YOLO(str(path))

def run_image_inference(model, image_path):
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found at: {path}")
    
    return model.predict(
        source=str(path),
        imgsz=640,
        conf=0.35, 
        iou=0.15,
        device='cpu',
        verbose=False
    )[0].plot(labels=True, boxes=True)

def display_and_save_result(pred_bgr, output_path="./pt_perfect_prediction.jpg"):
    pred_rgb = cv2.cvtColor(pred_bgr, cv2.COLOR_BGR2RGB)
    plt.figure(figsize=(10, 10))
    plt.imshow(pred_rgb)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight', dpi=150)
    plt.show()

def main():
    PT_PATH = r"runs\detect\YOLO_CropWeed_2Class\train\weights\best.pt"
    IMAGE_PATH = "test.png"
    
    model = load_pt_model(PT_PATH)
    annotated_frame = run_image_inference(model, IMAGE_PATH)
    display_and_save_result(annotated_frame)

if __name__ == "__main__":
    main()