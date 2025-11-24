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
    
    # Get frame width after resize
    frame_width = clip.w
    
    # Calculate usable panning range (only show full width portions)
    max_pan = max(0, frame_width - video_width)
    
    # Apply left-to-right panning
    def pan_effect(get_frame, t):
        frame = get_frame(t)
        
        # Calculate pan position (left to right across the image)
        # This ensures we only show the middle usable portion
        pan_position = int((t / clip.duration) * max_pan)
        
        # Crop frame from left to right, ensuring we stay within bounds
        end_position = min(pan_position + video_width, frame.shape[1])
        start_position = max(0, end_position - video_width)
        
        cropped = frame[:, start_position:end_position]
        
        # Pad if needed to maintain video_width
        if cropped.shape[1] < video_width:
            padding = video_width - cropped.shape[1]
            cropped = np.pad(cropped, ((0, 0), (0, padding), (0, 0)), mode='edge')
        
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