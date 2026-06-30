from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv

load_dotenv()  # loads ANTHROPIC_API_KEY from a local .env file, if present

from parser import extract_text
from ats_scorer import calculate_ats_score, find_missing_keywords
from grammar_check import check_grammar
from suggestions import generate_suggestions

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB limit

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'docx'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file uploaded'}), 400

    file = request.files['resume']
    job_description = request.form.get('job_description', '')

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Only PDF and DOCX files are supported'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    try:
        try:
            resume_text = extract_text(filepath)
        except RuntimeError as e:
            return jsonify({'error': str(e)}), 400

        if not resume_text.strip():
            return jsonify({'error': 'Could not extract text from this file.'}), 400

        ats_score, score_breakdown = calculate_ats_score(resume_text, job_description)
        missing_keywords = find_missing_keywords(resume_text, job_description)
        grammar_issues = check_grammar(resume_text)
        suggestions = generate_suggestions(resume_text, missing_keywords, grammar_issues, score_breakdown)

        result = {
            'ats_score': ats_score,
            'score_breakdown': score_breakdown,
            'missing_keywords': missing_keywords,
            'grammar_issues': grammar_issues,
            'suggestions': suggestions,
            'word_count': len(resume_text.split())
        }

        return jsonify(result)

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
