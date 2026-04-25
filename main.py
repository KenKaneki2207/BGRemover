from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
import io
from PIL import Image
from rembg import remove
import base64

app = FastAPI()

def image_to_base64(img: Image.Image) -> str:
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

@app.post("/image")
async def process_image(file: UploadFile = File(...)):
    # Read the uploaded file content
    content = await file.read()
    input_img = Image.open(io.BytesIO(content))

    # Resize the image if it's larger than 1024x1024
    if max(input_img.size) > 1024:
        input_img.thumbnail((1024, 1024), Image.Resampling.LANCZOS)

    # Remove the background
    output_img_light = remove(input_img, bgcolor=[255,255,255,255])
    output_img_dark = remove(input_img, bgcolor=[20,20,20,255])

    # Convert to base64
    light_base64 = image_to_base64(output_img_light)
    dark_base64 = image_to_base64(output_img_dark)

    # Return both images as base64 strings
    return {
        "light_image": light_base64,
        "dark_image": dark_base64
    }