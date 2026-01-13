import os
import uuid
from flask import request, send_file, abort
from PyPDF2 import PdfReader, PdfWriter

OUTPUT_FOLDER = "outputs"

def rotate_pdf():
    file = request.files.get("images")
    # Get rotation degree from form (default to 90 if not provided)
    rotation_deg = int(request.form.get("rotation", 90))

    if not file:
        abort(400, "No file uploaded")

    uid = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_FOLDER, f"rotated_{uid}.pdf")

    try:
        reader = PdfReader(file)
        writer = PdfWriter()

        for page in reader.pages:
            # Apply rotation to each page
            page.rotate(rotation_deg)
            writer.add_page(page)

        with open(output_path, "wb") as f_out:
            writer.write(f_out)

    except Exception as e:
        print(f"Rotation Error: {e}")
        abort(500, "Failed to rotate PDF")

    return send_file(os.path.abspath(output_path), as_attachment=True, download_name="rotated_document.pdf")