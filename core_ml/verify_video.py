import cv2
from pathlib import Path
from ultralytics import YOLO

def load_model(model_path):
    return YOLO(str(model_path), task="detect")

def get_video_writer(input_path, output_path):
    cap = cv2.VideoCapture(str(input_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cap.release()

    if width == 0 or height == 0:
        return None

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    return cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))

def process_frame(model, frame, conf, iou):
    results = model.predict(source=frame, imgsz=640, conf=conf, iou=iou, verbose=False)
    return results[0].plot()

def run_inference(model, input_video, output_video, conf=0.55, iou=0.45):
    writer = get_video_writer(input_video, output_video)
    if writer is None:
        return

    cap = cv2.VideoCapture(str(input_video))
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        annotated_frame = process_frame(model, frame, conf, iou)
        writer.write(annotated_frame)

    cap.release()
    writer.release()

def main():
    model_path = Path(r"runs\detect\YOLO_CropWeed_2Class\export\crop_weed_detector_fp16.onnx")
    input_path = Path("random_field.mp4")
    output_path = Path("output_random_field.mp4")

    model = load_model(model_path)
    run_inference(model, input_path, output_path)

if __name__ == "__main__":
    main()