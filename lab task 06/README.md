# AI-Powered Object Counting in Video Application

A complete Computer Vision web application using Python, OpenCV, Flask, and YOLOv8 for detecting and counting objects in videos.

## Features

- **AI Object Detection**: Uses YOLOv8 (COCO dataset) for real-time object detection
- **Line Crossing Detection**: Counts objects that cross a horizontal line
- **Multi-Object Tracking**: Tracks persons, cars, bicycles, motorcycles, buses, and trucks
- **Modern Web Interface**: Clean, responsive frontend with real-time progress updates
- **Video Processing**: Frame-by-frame analysis with bounding boxes and labels
- **Results Dashboard**: Visual display of object counts with download option

## Project Structure

```
Task 08/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── models/               # YOLO model files (auto-downloaded)
├── uploads/              # Uploaded video files
├── results/              # Processed video outputs
│
├── static/
│   └── style.css         # Frontend styles
│
└── templates/
    ├── index.html        # Homepage & upload form
    └── result.html       # Results display page
```

## Requirements

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Navigate to the project folder**:
   ```bash
   cd "Task 08"
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On Linux/Mac:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

1. **Start the Flask server**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:5000
   ```

3. **Upload a video** and wait for processing to complete.

4. **View results** with object counts and annotated video.

## Supported Objects

The application detects and counts the following objects from the COCO dataset:

| Object | Icon | Color |
|--------|------|-------|
| Person | 🚶 | Green |
| Car | 🚗 | Blue |
| Bicycle | 🚲 | Orange |
| Motorcycle | 🏍️ | Magenta |
| Bus | 🚌 | Yellow |
| Truck | 🚚 | Purple |

## How It Works

1. **Upload**: User uploads a video through the web interface
2. **Processing**: Each frame is analyzed using YOLOv8 object detection
3. **Tracking**: Objects are tracked across frames using unique IDs
4. **Counting**: When an object's centroid crosses the horizontal line (middle of frame), it's counted
5. **Output**: Processed video with bounding boxes, labels, and count overlay

## Technical Details

- **Model**: YOLOv8n (Nano) - Lightweight and fast
- **Framework**: Flask (Python web framework)
- **Computer Vision**: OpenCV for video processing
- **Object Detection**: Ultralytics YOLO library
- **Tracking**: Built-in YOLO tracking with object persistence

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Homepage with upload form |
| `/upload` | POST | Handle video upload |
| `/process` | GET | Show processing progress |
| `/status` | GET | JSON API for processing status |
| `/result` | GET | Display results page |
| `/results/<filename>` | GET | Serve processed video |

## Supported Video Formats

- MP4
- AVI
- MOV
- MKV
- WMV

Maximum file size: 500MB

## Troubleshooting

### Model not downloading
The YOLOv8 model is automatically downloaded on first run. Ensure you have an internet connection.

### Video processing is slow
YOLOv8n (nano) is used for faster processing. For even faster results:
- Use shorter videos
- Reduce video resolution before uploading

### No objects detected
- Ensure the video contains objects from the supported list
- Check that the video quality is good enough for detection
- Objects must be visible and not too small

## License

This project is for educational purposes only.

## Credits

- **YOLOv8**: Ultralytics (https://ultralytics.com/)
- **Flask**: Pallets Projects (https://flask.palletsprojects.com/)
- **OpenCV**: Open Source Computer Vision Library
