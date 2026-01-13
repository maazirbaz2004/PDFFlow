from PyPDF2 import PdfReader, PdfWriter
from flask import request, send_file, abort
from zipfile import ZipFile
import uuid, os

OUTPUT_FOLDER = "outputs"

def split_pdf():
    # Syncing with upload.js which sends files under 'images'
    file = request.files.get("images")
    if not file:
        abort(400, "No file uploaded")

    try:
        reader = PdfReader(file)
        uid = str(uuid.uuid4())
        zip_filename = f"split_{uid}.zip"
        zip_path = os.path.join(OUTPUT_FOLDER, zip_filename)

        with ZipFile(zip_path, "w") as zipf:
            for i, page in enumerate(reader.pages):
                writer = PdfWriter()
                writer.add_page(page)

                # Page filename inside the ZIP
                page_filename = f"page_{i+1}.pdf"
                # Temporary path for writing before zipping
                temp_page_path = os.path.join(OUTPUT_FOLDER, f"{uid}_{page_filename}")
                
                with open(temp_page_path, "wb") as f:
                    writer.write(f)

                # arcname ensures the ZIP doesn't contain folder paths
                zipf.write(temp_page_path, arcname=page_filename)
                os.remove(temp_page_path)

    except Exception as e:
        print(f"Split Error: {e}")
        abort(500, "Split failed")

    return send_file(os.path.abspath(zip_path), as_attachment=True, download_name="split_pages.zip")