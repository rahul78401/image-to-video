import os
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from moviepy.editor import ImageClip, vfx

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

    # Load image and make video
    clip = (
        ImageClip(input_path)
        .resize(width=1280)
        .set_duration(5)
        .fx(vfx.fadein, 1)         # smooth fade-in
        .fx(vfx.resize, 1.2)       # small zoom effect
    )

    clip.write_videofile(output_path, fps=30)

    return FileResponse(output_path, media_type="video/mp4", filename="output.mp4")
