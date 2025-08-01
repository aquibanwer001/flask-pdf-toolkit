from flask import Flask, render_template, request, send_file
from fpdf import FPDF
from PyPDF2 import PdfMerger
from pdfminer.high_level import extract_text
from PIL import Image

import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
CONVERTED_FOLDER = 'converted'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CONVERTED_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/text-to-pdf', methods=['POST'])
def text_to_pdf():
    text = request.form['text']
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in text.split('\n'):
        pdf.cell(200, 10, txt=line, ln=True)
    file_path = os.path.join(CONVERTED_FOLDER, "text_output.pdf")
    pdf.output(file_path)
    return send_file(file_path, as_attachment=True)

@app.route('/merge-pdf', methods=['POST'])
def merge_pdf():
    files = request.files.getlist('pdfs')
    merger = PdfMerger()
    for f in files:
        f_path = os.path.join(UPLOAD_FOLDER, f.filename)
        f.save(f_path)
        merger.append(f_path)
    output_path = os.path.join(CONVERTED_FOLDER, "merged.pdf")
    merger.write(output_path)
    merger.close()
    return send_file(output_path, as_attachment=True)

@app.route('/pdf-to-text', methods=['POST'])
def pdf_to_text():
    pdf_file = request.files['pdf']
    pdf_path = os.path.join(UPLOAD_FOLDER, pdf_file.filename)
    pdf_file.save(pdf_path)
    text = extract_text(pdf_path)
    return f"<pre>{text}</pre>"

if __name__ == '__main__':
    app.run(debug=True)




@app.route('/image-to-pdf', methods=['POST'])
def image_to_pdf():
    files = request.files.getlist('images')
    images = []

    for file in files:
        img = Image.open(file).convert('RGB')
        images.append(img)

    if not images:
        return "No images uploaded", 400

    output_path = os.path.join(CONVERTED_FOLDER, f"images_{uuid.uuid4().hex}.pdf")
    images[0].save(output_path, save_all=True, append_images=images[1:])
    
    return send_file(output_path, as_attachment=True)
