import os
import uuid
from flask import request, send_file, abort
from pdf2image import convert_from_bytes
from zipfile import ZipFile

OUTPUT_FOLDER = "outputs"
UPLOAD_FOLDER = "uploads"

def pdf_to_images():
    # Syncing with the frontend 'name' attribute
    if "images" not in request.files:
        abort(400, "No file uploaded")

    file = request.files["images"]
    if not file.filename.lower().endswith(".pdf"):
        abort(400, "Invalid file type. Please upload a PDF.")

    uid = str(uuid.uuid4())
    zip_filename = f"images_{uid}.zip"
    zip_path = os.path.join(OUTPUT_FOLDER, zip_filename)

    try:
        # Convert PDF bytes to a list of PIL images
        images = convert_from_bytes(file.read())

        with ZipFile(zip_path, "w") as zipf:
            for i, img in enumerate(images):
                # Save temp images in the uploads folder
                img_name = f"page_{i+1}_{uid}.jpg"
                img_temp_path = os.path.join(UPLOAD_FOLDER, img_name)
                
                img.save(img_temp_path, "JPEG", quality=90)
                
                # Write to zip using an arcname to avoid saving the folder structure inside the zip
                zipf.write(img_temp_path, arcname=f"page_{i+1}.jpg")
                
                # Immediate cleanup of the temp image
                os.remove(img_temp_path)

    except Exception as e:
        print(f"Error: {e}") # Log for debugging
        abort(500, "Conversion failed")

    # absolute path ensures send_file finds it from the 'tools' subfolder
    return send_file(os.path.abspath(zip_path), as_attachment=True, download_name="converted_images.zip")