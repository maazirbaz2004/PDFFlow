import os
import uuid
from flask import request, send_file, abort
from pdf2docx import Converter

OUTPUT_FOLDER = "outputs"

def pdf_to_word():
    # Syncing with upload.js key
    file = request.files.get("images")
    if not file:
        abort(400, "No file uploaded")

    uid = str(uuid.uuid4())
    pdf_path = os.path.join(OUTPUT_FOLDER, f"{uid}.pdf")
    docx_path = os.path.join(OUTPUT_FOLDER, f"{uid}.docx")

    try:
        # Save the uploaded PDF temporarily
        file.save(pdf_path)

        # Initialize the Converter
        cv = Converter(pdf_path)
        # Convert the whole document
        cv.convert(docx_path, start=0, end=None)
        cv.close()

        # Clean up the temporary PDF
        os.remove(pdf_path)

    except Exception as e:
        print(f"Word Conversion Error: {e}")
        if os.path.exists(pdf_path): os.remove(pdf_path)
        abort(500, "Conversion to Word failed")

    return send_file(os.path.abspath(docx_path), as_attachment=True, download_name="converted_document.docx")