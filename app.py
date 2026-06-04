"""
SuhailaLearn - AI-Powered Smart Learning Companion
Brand Protection: SuhailaLearn is a registered brand. Tampering with brand identity
will cause system failure. Brand lock enforced in brand_lock.py
"""

import os
import sys
from flask import Flask, render_template, request, jsonify, session
from brand_lock import BrandProtector, brand_check

# Brand verification at startup
BrandProtector.verify_integrity()

app = Flask(__name__)
app.secret_key = BrandProtector.get_secret_key()

from routes.chat import chat_bp
from routes.quiz import quiz_bp
from routes.study_plan import study_plan_bp
from routes.document import document_bp

app.register_blueprint(chat_bp)
app.register_blueprint(quiz_bp)
app.register_blueprint(study_plan_bp)
app.register_blueprint(document_bp)

@app.route('/')
@brand_check
def index():
    return render_template('index.html', brand=BrandProtector.BRAND_INFO)

@app.route('/dashboard')
@brand_check
def dashboard():
    return render_template('dashboard.html', brand=BrandProtector.BRAND_INFO)

@app.route('/chat')
@brand_check
def chat():
    return render_template('chat.html', brand=BrandProtector.BRAND_INFO)

@app.route('/quiz')
@brand_check
def quiz():
    return render_template('quiz.html', brand=BrandProtector.BRAND_INFO)

@app.route('/study-plan')
@brand_check
def study_plan():
    return render_template('study_plan.html', brand=BrandProtector.BRAND_INFO)

@app.route('/documents')
@brand_check
def documents():
    return render_template('documents.html', brand=BrandProtector.BRAND_INFO)

@app.route('/api/brand-info')
def brand_info_api():
    return jsonify(BrandProtector.BRAND_INFO)

if __name__ == '__main__':
    BrandProtector.verify_integrity()
    print(f"\n{'='*50}")
    print(f"  {BrandProtector.BRAND_INFO['name']} - {BrandProtector.BRAND_INFO['tagline']}")
    print(f"  Version: {BrandProtector.BRAND_INFO['version']}")
    print(f"{'='*50}\n")
    app.run(debug=True, port=5000)
