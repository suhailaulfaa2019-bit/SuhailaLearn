"""SuhailaLearn - Document Routes"""

import os
import uuid
from flask import Blueprint, request, jsonify, session
from werkzeug.utils import secure_filename
from gemini_service import analyze_document, generate_document_quiz
from storage import save_document, get_documents, get_document_content, delete_document, get_or_create_user
from config import UPLOAD_FOLDER, ALLOWED_EXTENSIONS

document_bp = Blueprint('document', __name__)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        get_or_create_user(session['session_id'])
    return session['session_id']


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text(file_path, filename):
    """Extract text from uploaded file."""
    ext = filename.rsplit('.', 1)[1].lower()
    try:
        if ext == 'txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        elif ext == 'pdf':
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = ""
                    for page in reader.pages:
                        text += page.extract_text() + "\n"
                    return text
            except ImportError:
                return f"[File PDF: {filename}. Install PyPDF2 untuk ekstraksi teks otomatis: pip install PyPDF2]"
        elif ext == 'docx':
            try:
                import docx
                doc = docx.Document(file_path)
                return "\n".join([para.text for para in doc.paragraphs])
            except ImportError:
                return f"[File DOCX: {filename}. Install python-docx untuk ekstraksi teks: pip install python-docx]"
    except Exception as e:
        return f"Gagal membaca file: {str(e)}"
    return ""


@document_bp.route('/api/document/upload', methods=['POST'])
def upload():
    try:
        session_id = get_session_id()

        if 'file' not in request.files:
            return jsonify({"error": "Tidak ada file yang diupload"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "Nama file kosong"}), 400

        if not allowed_file(file.filename):
            return jsonify({"error": "Tipe file tidak didukung. Gunakan PDF, TXT, atau DOCX"}), 400

        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
        file.save(file_path)

        content = extract_text(file_path, filename)
        doc_id = save_document(session_id, filename, content, file_path)

        return jsonify({
            "success": True,
            "doc_id": doc_id,
            "filename": filename,
            "content_length": len(content)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.route('/api/document/list', methods=['GET'])
def list_docs():
    session_id = get_session_id()
    docs = get_documents(session_id)
    return jsonify({"documents": docs})


@document_bp.route('/api/document/analyze', methods=['POST'])
def analyze():
    try:
        session_id = get_session_id()
        data = request.json
        doc_id = data.get('doc_id')
        question = data.get('question', '')

        content = get_document_content(session_id, doc_id)
        if content is None:
            return jsonify({"error": "Dokumen tidak ditemukan"}), 404

        result = analyze_document(content, question if question else None)
        return jsonify({"success": True, "analysis": result})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.route('/api/document/quiz', methods=['POST'])
def doc_quiz():
    try:
        session_id = get_session_id()
        data = request.json
        doc_id = data.get('doc_id')
        num_questions = int(data.get('num_questions', 5))

        content = get_document_content(session_id, doc_id)
        if content is None:
            return jsonify({"error": "Dokumen tidak ditemukan"}), 404

        quiz_data = generate_document_quiz(content, num_questions)
        return jsonify({"success": True, "quiz": quiz_data})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@document_bp.route('/api/document/<doc_id>', methods=['DELETE'])
def delete_doc(doc_id):
    session_id = get_session_id()
    success = delete_document(session_id, doc_id)
    if success:
        return jsonify({"success": True})
    return jsonify({"error": "Dokumen tidak ditemukan"}), 404
