import cv2
import numpy as np
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort

class ObjectTracker:
    def __init__(self, model_path="yolov8n.pt", max_age=30):
        # Initialize YOLOv8 model
        self.model = YOLO(model_path)
        
        # Initialize DeepSORT
        self.tracker = DeepSort(max_age=max_age)
        
        # Define some colors for bounding boxes
        self.colors = np.random.randint(0, 255, size=(200, 3), dtype="uint8")
        
    def process_frame(self, frame):
        # Run YOLO inference
        results = self.model(frame, stream=True, verbose=False)
        
        detections = []
        # Parse results
        for r in results:
            boxes = r.boxes
            for box in boxes:
                # Get bounding box coordinates in xyxy format
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                # Get confidence
                conf = float(box.conf[0].cpu().numpy())
                # Get class ID
                cls_id = int(box.cls[0].cpu().numpy())
                
                # We can filter classes if needed, e.g. only person (0)
                # But let's detect all for now
                
                # DeepSORT expects detections in ( [left,top,w,h], confidence, detection_class ) format
                w = x2 - x1
                h = y2 - y1
                detections.append(([x1, y1, w, h], conf, self.model.names[cls_id]))
                
        # Update tracker with detections
        # Note: frame must be passed if we want appearance features to be used, but DeepSort Realtime uses bounding box coordinates by default
        tracks = self.tracker.update_tracks(detections, frame=frame)
        
        # Draw tracks
        for track in tracks:
            if not track.is_confirmed():
                continue
            
            track_id = track.track_id
            ltrb = track.to_ltrb() # Left, Top, Right, Bottom
            class_name = track.get_det_class()
            
            x1, y1, x2, y2 = map(int, ltrb)
            
            # Use color based on track ID
            color = [int(c) for c in self.colors[int(track_id) % len(self.colors)]]
            
            # Draw bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"ID: {track_id} {class_name}"
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
        return frame
