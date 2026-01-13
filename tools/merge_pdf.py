from PyPDF2 import PdfMerger
from flask import request, send_file, abort
import uuid, os

OUTPUT_FOLDER = "outputs"

def merge_pdf():
    # Update this line to match your HTML/JS name attribute
    files = request.files.getlist("images") 

    if len(files) < 2:
        # This is where your error is currently triggering
        abort(400, "Upload at least 2 PDFs")

    merger = PdfMerger()
    uid = str(uuid.uuid4())
    output_path = os.path.join(OUTPUT_FOLDER, uid + ".pdf")

    try:
        for file in files:
            # Add a check to ensure we only process actual files
            if file.filename != '':
                merger.append(file)
                
        merger.write(output_path)
        merger.close()
    except Exception as e:
        print(f"Error: {e}")
        abort(500, "Merge failed")

    # Use abspath to ensure Flask finds the file correctly
    return send_file(os.path.abspath(output_path), as_attachment=True, download_name="merged.pdf")