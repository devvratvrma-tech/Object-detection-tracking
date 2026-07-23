import React, { useState, useEffect, useRef } from 'react';
import { Camera, Upload, StopCircle, Video, Activity } from 'lucide-react';

const API_URL = 'http://localhost:8000';

const VideoPlayer = () => {
  const [streamActive, setStreamActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const imageRef = useRef(null);

  const startWebcam = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await fetch(`${API_URL}/start_webcam`, { method: 'POST' });
      if (!res.ok) throw new Error('Failed to start webcam');
      setStreamActive(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const uploadVideo = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    try {
      setLoading(true);
      setError(null);
      const res = await fetch(`${API_URL}/upload_video`, {
        method: 'POST',
        body: formData,
      });
      if (!res.ok) throw new Error('Failed to upload video');
      setStreamActive(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const stopStream = async () => {
    try {
      await fetch(`${API_URL}/stop_stream`);
      setStreamActive(false);
    } catch (err) {
      console.error(err);
    }
  };

  // When stream gets active, we set the src of the image to the video feed endpoint
  useEffect(() => {
    if (streamActive && imageRef.current) {
      // Add a timestamp to prevent caching
      imageRef.current.src = `${API_URL}/video_feed?t=${new Date().getTime()}`;
    }
  }, [streamActive]);

  return (
    <div className="main-content">
      <div className="glass-panel">
        <div className="video-container">
          {streamActive ? (
            <img 
              ref={imageRef} 
              className="video-feed" 
              alt="Live object detection feed" 
              onError={() => setError('Lost connection to video stream')}
            />
          ) : (
            <div className="video-placeholder">
              <Activity size={48} />
              <p>{loading ? 'Starting stream...' : 'No active stream. Start webcam or upload a video.'}</p>
              {error && <p style={{color: 'var(--danger-color)'}}>{error}</p>}
            </div>
          )}
        </div>
      </div>

      <div className="glass-panel controls-panel">
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <h2>Controls</h2>
          <div className="status-badge">
            <div className={`status-dot ${streamActive ? 'active' : ''}`}></div>
            {streamActive ? 'Live' : 'Offline'}
          </div>
        </div>

        <div className="control-group">
          <h3>Input Source</h3>
          <button 
            className="btn btn-primary" 
            onClick={startWebcam}
            disabled={streamActive || loading}
          >
            <Camera size={20} />
            Use Webcam
          </button>
          
          <div className="file-input-wrapper">
            <button 
              className="btn btn-primary" 
              style={{width: '100%'}}
              disabled={streamActive || loading}
            >
              <Upload size={20} />
              Upload Video
            </button>
            <input 
              type="file" 
              accept="video/*" 
              onChange={uploadVideo}
              disabled={streamActive || loading}
            />
          </div>
        </div>

        <div className="control-group" style={{marginTop: 'auto'}}>
          <h3>Actions</h3>
          <button 
            className="btn btn-danger" 
            onClick={stopStream}
            disabled={!streamActive}
          >
            <StopCircle size={20} />
            Stop Stream
          </button>
        </div>
      </div>
    </div>
  );
};

export default VideoPlayer;
