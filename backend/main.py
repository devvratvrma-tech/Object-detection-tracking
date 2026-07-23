from fastapi import FastAPI, File, UploadFile, BackgroundTasks
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import threading
import tempfile
import os
from tracker import ObjectTracker

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

tracker = ObjectTracker()

# Global variables for controlling streams
video_capture = None
is_streaming = False
stream_lock = threading.Lock()

def generate_frames():
    global video_capture, is_streaming
    
    while True:
        with stream_lock:
            if not is_streaming or video_capture is None:
                break
            
            success, frame = video_capture.read()
            if not success:
                break
                
        # Process the frame using our tracker
        processed_frame = tracker.process_frame(frame)
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', processed_frame)
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        
        # Yield frame in multipart format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
               
    if video_capture is not None:
        video_capture.release()

@app.get("/")
def read_root():
    return {"message": "Object Tracking API"}

@app.post("/start_webcam")
def start_webcam():
    global video_capture, is_streaming
    
    with stream_lock:
        if video_capture is not None:
            video_capture.release()
            
        # Initialize webcam (0 is usually the default laptop webcam)
        video_capture = cv2.VideoCapture(0)
        is_streaming = True
        
    return {"status": "Webcam started"}

@app.post("/upload_video")
async def upload_video(file: UploadFile = File(...)):
    global video_capture, is_streaming
    
    # Save uploaded video to a temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    contents = await file.read()
    
    with open(temp_file.name, "wb") as f:
        f.write(contents)
        
    with stream_lock:
        if video_capture is not None:
            video_capture.release()
            
        video_capture = cv2.VideoCapture(temp_file.name)
        is_streaming = True
        
    return {"status": "Video loaded successfully"}

@app.get("/stop_stream")
def stop_stream():
    global is_streaming
    with stream_lock:
        is_streaming = False
    return {"status": "Stream stopped"}

@app.get("/video_feed")
def video_feed():
    return StreamingResponse(generate_frames(), media_type="multipart/x-mixed-replace; boundary=frame")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
