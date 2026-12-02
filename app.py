from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import re
import os

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests for React frontend

# Temporary directory for file uploads
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def extract_text_from_pdf(file_path):
    """Extract text from a PDF file."""
    try:
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page in reader.pages:
                text += page.extract_text() or ''
        return text
    except Exception as e:
        return None, str(e)

def find_answer_in_text(text, question):
    """Find an answer in the text based on the question (simple keyword matching)."""
    # Clean the question and text
    question = question.lower().strip()
    text = text.lower()

    # Split text into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    # Simple keyword matching
    keywords = question.split()
    best_sentence = None
    max_matches = 0

    for sentence in sentences:
        matches = sum(1 for keyword in keywords if keyword in sentence)
        if matches > max_matches:
            max_matches = matches
            best_sentence = sentence

    return best_sentence.capitalize() if best_sentence else "No relevant information found."

@app.route('/ask', methods=['POST'])
def ask_question():
    if 'file' not in request.files or 'question' not in request.form:
        return jsonify({'error': 'Missing file or question'}), 400

    file = request.files['file']
    question = request.form['question']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Save the uploaded file
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(file_path)

    # Extract text from the PDF
    text, error = extract_text_from_pdf(file_path)
    if error:
        os.remove(file_path)
        return jsonify({'error': f'Failed to process PDF: {error}'}), 500

    # Find the answer
    answer = find_answer_in_text(text, question)

    # Clean up the uploaded file
    os.remove(file_path)

    return jsonify({'answer': answer})

if __name__ == '__main__':
    app.run(debug=True)