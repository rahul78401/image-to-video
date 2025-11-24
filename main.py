import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from moviepy.editor import ImageClip, vfx
from PIL import Image

app = FastAPI()

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"

# Create folders if not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.post("/generate-video")
async def generate_video(image: UploadFile = File(...)):
    input_path = f"{UPLOAD_FOLDER}/{image.filename}"
    output_path = f"{OUTPUT_FOLDER}/output.mp4"

    # Save uploaded image
    with open(input_path, "wb") as f:
        f.write(await image.read())

    # Load image and get dimensions
    img = Image.open(input_path)
    img_width, img_height = img.size
    
    # Video dimensions 9:16 ratio (1080x1920)
    video_width = 1080
    video_height = 1920
    
    # Load image clip with 8 seconds duration
    clip = ImageClip(input_path).set_duration(8)
    
    # Resize image to fit 9:16 ratio while maintaining aspect
    clip = clip.resize(height=video_height)
    
    # Apply left-to-right panning
    def pan_effect(get_frame, t):
        frame = get_frame(t)
        frame_width = frame.shape[1]
        
        # Calculate pan position (left to right across the image)
        max_pan = max(0, frame_width - video_width)
        pan_position = int((t / clip.duration) * max_pan)
        
        # Crop frame from left to right
        cropped = frame[:, pan_position:pan_position + video_width]
        
        return cropped
    
    # Apply panning effect
    panned_clip = clip.fl(pan_effect)
    
    # Write video file
    panned_clip.write_videofile(
        output_path, 
        fps=30,
        verbose=False,
        logger=None
    )

    return FileResponse(output_path, media_type="video/mp4", filename="output.mp4")