import os
import uuid
from flask import request, send_file, abort
from PIL import Image, ExifTags

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}
OUTPUT_FOLDER = "outputs"

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def correct_image_orientation(img):
    try:
        for orientation in ExifTags.TAGS:
            if ExifTags.TAGS[orientation] == "Orientation":
                break

        exif = img._getexif()
        if exif:
            value = exif.get(orientation)
            if value == 3:
                img = img.rotate(180, expand=True)
            elif value == 6:
                img = img.rotate(270, expand=True)
            elif value == 8:
                img = img.rotate(90, expand=True)
    except Exception:
        pass
    return img

def image_to_pdf():
    files = request.files.getlist("images")

    if not files:
        abort(400, "No files uploaded")

    images = []
    uid = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_FOLDER, uid + ".pdf")

    try:
        for file in files:
            if not allowed_file(file.filename):
                abort(400, "Invalid file type")

            img = Image.open(file)
            img = correct_image_orientation(img).convert("RGB")
            images.append(img)

        images[0].save(
            output_path,
            save_all=True,
            append_images=images[1:]
        )

    except Exception:
        abort(500, "Conversion failed")

    return send_file(output_path, as_attachment=True, download_name="converted.pdf")
