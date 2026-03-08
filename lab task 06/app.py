"""
AI-Powered Object Counting in Video Application
================================================
A Flask web application that uses YOLOv8 for object detection
and counts objects crossing a horizontal line in uploaded videos.

Author: AI Engineer
Date: 2024
"""

import os
import cv2
import numpy as np
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from werkzeug.utils import secure_filename
from ultralytics import YOLO
import threading
import time

# Initialize Flask application
app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Configuration
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'
MODELS_FOLDER = 'models'
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv', 'wmv'}
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Create necessary directories
for folder in [UPLOAD_FOLDER, RESULTS_FOLDER, MODELS_FOLDER]:
    os.makedirs(folder, exist_ok=True)

# Global variables for processing status
processing_status = {
    'is_processing': False,
    'progress': 0,
    'message': '',
    'result_video': None,
    'counts': {}
}

# COCO class names for objects we want to count
TARGET_CLASSES = {
    0: 'person',
    1: 'bicycle',
    2: 'car',
    3: 'motorcycle',
    5: 'bus',
    7: 'truck'
}

# Class colors for visualization (BGR format)
CLASS_COLORS = {
    'person': (0, 255, 0),      # Green
    'bicycle': (255, 165, 0),   # Orange
    'car': (255, 0, 0),         # Blue
    'motorcycle': (255, 0, 255), # Magenta
    'bus': (0, 255, 255),       # Yellow
    'truck': (128, 0, 128)      # Purple
}


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_yolo_model():
    """
    Load the YOLOv8 model. Downloads automatically if not available.
    Uses YOLOv8n (nano) for faster processing.
    """
    model_path = os.path.join(MODELS_FOLDER, 'yolov8n.pt')
    
    # YOLOv8 will automatically download the model if not present
    print("Loading YOLOv8 model...")
    model = YOLO('yolov8n.pt')
    print("Model loaded successfully!")
    
    return model


def get_centroid(box):
    """Calculate the centroid of a bounding box."""
    x1, y1, x2, y2 = box
    return (int((x1 + x2) / 2), int((y1 + y2) / 2))


def process_video(input_path, output_path):
    """
    Process the uploaded video with object detection and counting.
    
    Args:
        input_path: Path to the input video file
        output_path: Path to save the processed video
    """
    global processing_status
    
    try:
        # Load YOLO model
        model = load_yolo_model()
        
        # Open video capture
        cap = cv2.VideoCapture(input_path)
        
        if not cap.isOpened():
            processing_status['message'] = 'Error: Could not open video file'
            processing_status['is_processing'] = False
            return
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Define the counting line (horizontal line at middle of frame)
        line_y = height // 2
        line_start = (0, line_y)
        line_end = (width, line_y)
        
        # Initialize video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        # Initialize counters
        object_counts = {
            'person': 0,
            'car': 0,
            'bicycle': 0,
            'motorcycle': 0,
            'bus': 0,
            'truck': 0
        }
        
        # Track objects that have crossed the line
        # Key: object_id, Value: (class_name, last_y_position, counted)
        tracked_objects = {}
        
        frame_count = 0
        
        processing_status['message'] = 'Processing video...'
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Update progress
            progress = int((frame_count / total_frames) * 100)
            processing_status['progress'] = progress
            processing_status['message'] = f'Processing frame {frame_count}/{total_frames} ({progress}%)'
            
            # Run YOLO detection
            results = model.track(frame, persist=True, verbose=False)
            
            # Draw counting line
            cv2.line(frame, line_start, line_end, (0, 0, 255), 3)
            cv2.putText(frame, "Counting Line", (10, line_y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Process detections
            if results[0].boxes is not None and len(results[0].boxes) > 0:
                boxes = results[0].boxes
                
                for i, box in enumerate(boxes):
                    # Get box coordinates
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    
                    # Get class and confidence
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    
                    # Only process target classes with confidence > 0.5
                    if cls in TARGET_CLASSES and conf > 0.5:
                        class_name = TARGET_CLASSES[cls]
                        color = CLASS_COLORS.get(class_name, (255, 255, 255))
                        
                        # Get object ID for tracking (if available)
                        obj_id = int(box.id[0]) if box.id is not None else i
                        
                        # Calculate centroid
                        centroid = get_centroid((x1, y1, x2, y2))
                        cx, cy = centroid
                        
                        # Line crossing detection
                        if obj_id in tracked_objects:
                            prev_class, prev_y, counted = tracked_objects[obj_id]
                            
                            # Check if object crossed the line (from top to bottom or bottom to top)
                            if not counted:
                                if (prev_y < line_y and cy >= line_y) or (prev_y > line_y and cy <= line_y):
                                    object_counts[class_name] += 1
                                    tracked_objects[obj_id] = (class_name, cy, True)
                        else:
                            tracked_objects[obj_id] = (class_name, cy, False)
                        
                        # Update tracking position
                        if obj_id in tracked_objects:
                            _, _, counted = tracked_objects[obj_id]
                            tracked_objects[obj_id] = (class_name, cy, counted)
                        
                        # Draw bounding box
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                        
                        # Draw label with class name and confidence
                        label = f"{class_name}: {conf:.2f}"
                        label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                        cv2.rectangle(frame, (x1, y1 - label_size[1] - 10), 
                                     (x1 + label_size[0], y1), color, -1)
                        cv2.putText(frame, label, (x1, y1 - 5), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                        
                        # Draw centroid
                        cv2.circle(frame, centroid, 5, color, -1)
            
            # Draw count overlay
            overlay_y = 30
            cv2.rectangle(frame, (10, 10), (250, 200), (0, 0, 0), -1)
            cv2.rectangle(frame, (10, 10), (250, 200), (255, 255, 255), 2)
            cv2.putText(frame, "Object Counts:", (20, overlay_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            overlay_y += 30
            for obj_name, count in object_counts.items():
                color = CLASS_COLORS.get(obj_name, (255, 255, 255))
                cv2.putText(frame, f"{obj_name}: {count}", (20, overlay_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                overlay_y += 25
            
            # Write frame to output video
            out.write(frame)
        
        # Release resources
        cap.release()
        out.release()
        
        # Update final status
        processing_status['counts'] = object_counts
        processing_status['result_video'] = os.path.basename(output_path)
        processing_status['progress'] = 100
        processing_status['message'] = 'Processing complete!'
        processing_status['is_processing'] = False
        
        print(f"Video processing complete. Results saved to {output_path}")
        print(f"Object counts: {object_counts}")
        
    except Exception as e:
        processing_status['message'] = f'Error during processing: {str(e)}'
        processing_status['is_processing'] = False
        print(f"Error processing video: {str(e)}")


@app.route('/')
def index():
    """Render the homepage with video upload form."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_video():
    """Handle video file upload."""
    global processing_status
    
    # Check if file was submitted
    if 'video' not in request.files:
        flash('No video file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['video']
    
    # Check if filename is empty
    if file.filename == '':
        flash('No video file selected', 'error')
        return redirect(url_for('index'))
    
    # Validate file type
    if not allowed_file(file.filename):
        flash('Invalid file type. Allowed types: mp4, avi, mov, mkv, wmv', 'error')
        return redirect(url_for('index'))
    
    # Save the uploaded file
    filename = secure_filename(file.filename)
    timestamp = int(time.time())
    unique_filename = f"{timestamp}_{filename}"
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(input_path)
    
    # Define output path
    output_filename = f"processed_{unique_filename}"
    # Ensure output is MP4
    if not output_filename.endswith('.mp4'):
        output_filename = output_filename.rsplit('.', 1)[0] + '.mp4'
    output_path = os.path.join(app.config['RESULTS_FOLDER'], output_filename)
    
    # Reset processing status
    processing_status = {
        'is_processing': True,
        'progress': 0,
        'message': 'Starting video processing...',
        'result_video': None,
        'counts': {}
    }
    
    # Start processing in background thread
    processing_thread = threading.Thread(target=process_video, args=(input_path, output_path))
    processing_thread.start()
    
    flash('Video uploaded successfully! Processing started...', 'success')
    return redirect(url_for('process'))


@app.route('/process')
def process():
    """Show processing progress page."""
    return render_template('index.html', processing=True, status=processing_status)


@app.route('/status')
def get_status():
    """API endpoint to get current processing status."""
    from flask import jsonify
    return jsonify(processing_status)


@app.route('/result')
def result():
    """Show the processing results page."""
    global processing_status
    
    if processing_status['result_video'] is None:
        flash('No processed video available. Please upload a video first.', 'error')
        return redirect(url_for('index'))
    
    return render_template('result.html', 
                         video_file=processing_status['result_video'],
                         counts=processing_status['counts'])


@app.route('/results/<filename>')
def serve_result(filename):
    """Serve processed video files."""
    return send_from_directory(app.config['RESULTS_FOLDER'], filename)


@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    flash('File is too large. Maximum size is 500MB.', 'error')
    return redirect(url_for('index'))


@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors."""
    flash('An internal error occurred. Please try again.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    print("=" * 60)
    print("AI-Powered Object Counting Application")
    print("=" * 60)
    print("\nStarting Flask server...")
    print("Open your browser and navigate to: http://localhost:5000")
    print("\nSupported objects: person, car, bicycle, motorcycle, bus, truck")
    print("Press Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
