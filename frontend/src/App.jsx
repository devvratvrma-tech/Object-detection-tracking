import React from 'react';
import VideoPlayer from './components/VideoPlayer';

function App() {
  return (
    <div className="container">
      <header className="header">
        <h1>AI Vision Tracker</h1>
        <p>Real-time Object Detection & Tracking with YOLOv8 and DeepSORT</p>
      </header>
      <main>
        <VideoPlayer />
      </main>
    </div>
  );
}

export default App;
