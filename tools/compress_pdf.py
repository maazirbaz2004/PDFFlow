import os
import uuid
import fitz  # PyMuPDF
from flask import request, send_file, abort

OUTPUT_FOLDER = "outputs"

def compress_pdf():
    file = request.files.get("images")
    if not file:
        abort(400, "No file uploaded")

    uid = str(uuid.uuid4())
    temp_path = os.path.join(OUTPUT_FOLDER, f"temp_{uid}.pdf")
    output_path = os.path.join(OUTPUT_FOLDER, f"compressed_{uid}.pdf")

    try:
        # Save the original file to disk first
        file.save(temp_path)
        
        # Open with PyMuPDF
        doc = fitz.open(temp_path)
        
        # Save with high compression settings
        # ez_save is a helper that applies common compression flags
        doc.save(
            output_path, 
            garbage=4,             # Eliminate unused objects
            deflate=True,           # Compress streams
            clean=True              # Fix and clean internal structure
        )
        doc.close()

        # Remove temp file
        os.remove(temp_path)

    except Exception as e:
        print(f"Compression Error: {e}")
        if os.path.exists(temp_path): os.remove(temp_path)
        abort(500, "Failed to compress PDF")

    return send_file(os.path.abspath(output_path), as_attachment=True, download_name="compressed.pdf")