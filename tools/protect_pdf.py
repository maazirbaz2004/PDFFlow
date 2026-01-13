import os
import uuid
from flask import request, send_file, abort
from PyPDF2 import PdfReader, PdfWriter

OUTPUT_FOLDER = "outputs"

def protect_pdf():
    file = request.files.get("images")
    password = request.form.get("password")

    if not file or not password:
        abort(400, "File and password are required")

    uid = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_FOLDER, f"protected_{uid}.pdf")

    try:
        reader = PdfReader(file)
        writer = PdfWriter()

        # Add all pages to the writer
        for page in reader.pages:
            writer.add_page(page)

        # Encrypt the PDF with the user's password
        writer.encrypt(password)

        with open(output_path, "wb") as f_out:
            writer.write(f_out)

    except Exception as e:
        print(f"Encryption Error: {e}")
        abort(500, "Failed to protect PDF")

    return send_file(os.path.abspath(output_path), as_attachment=True, download_name="protected_document.pdf")