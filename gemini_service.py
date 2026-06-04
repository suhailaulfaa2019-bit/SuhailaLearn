"""
SuhailaLearn - Gemini AI Service
Handles all interactions with Google Gemini 2.5 Flash API
"""

import requests
import json
from config import GEMINI_API_KEY, GEMINI_API_URL, GEMINI_MODEL


def call_gemini(prompt, system_instruction=None, temperature=0.7, max_tokens=8192):
    """
    Call Gemini 2.5 Flash API with a prompt.
    Returns the text response or raises an exception.
    """
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY tidak ditemukan. Silakan set di file .env")

    headers = {
        "Content-Type": "application/json",
    }

    contents = [{"role": "user", "parts": [{"text": prompt}]}]

    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
            "topP": 0.95,
            "topK": 40,
        }
    }

    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }

    url = f"{GEMINI_API_URL}?key={GEMINI_API_KEY}"

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()

        if "candidates" in data and data["candidates"]:
            candidate = data["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                return candidate["content"]["parts"][0].get("text", "")

        raise ValueError("Respons tidak valid dari Gemini API")

    except requests.exceptions.Timeout:
        raise ValueError("Request ke Gemini API timeout. Coba lagi.")
    except requests.exceptions.RequestException as e:
        raise ValueError(f"Error koneksi ke Gemini API: {str(e)}")


# ============================================================
# AI FUNCTIONS
# ============================================================

def answer_question(question, subject=None, chat_history=None):
    """Answer a student's question with AI."""
    system = """Kamu adalah SuhailaLearn AI Tutor, asisten belajar yang cerdas dan ramah.
Tugasmu adalah membantu siswa memahami konsep dengan penjelasan yang jelas, contoh yang relevan, 
dan cara yang mudah dipahami. Selalu berikan penjelasan step-by-step untuk konsep yang kompleks.
Gunakan bahasa yang sesuai (Indonesia atau Inggris sesuai pertanyaan siswa).
Tambahkan emoji yang relevan untuk membuat jawaban lebih menarik."""

    context = ""
    if chat_history:
        for msg in chat_history[-6:]:
            role = "Siswa" if msg["role"] == "user" else "Tutor"
            context += f"{role}: {msg['message']}\n"

    subject_ctx = f"Mata pelajaran: {subject}\n" if subject else ""
    full_prompt = f"{subject_ctx}{context}Siswa: {question}\nTutor:"

    return call_gemini(full_prompt, system_instruction=system)


def generate_study_plan(subject, duration_weeks, level, goals):
    """Generate a personalized study plan."""
    system = """Kamu adalah SuhailaLearn Study Planner. 
Buat rencana belajar yang terstruktur, realistis, dan adaptif.
Selalu format output sebagai JSON yang valid."""

    prompt = f"""Buat rencana belajar yang detail dan terstruktur dalam format JSON untuk:
- Mata Pelajaran: {subject}
- Durasi: {duration_weeks} minggu
- Tingkat: {level}
- Tujuan: {goals}

Format JSON yang harus dikembalikan:
{{
  "overview": "ringkasan rencana belajar",
  "weekly_goals": ["goal1", "goal2", ...],
  "weeks": [
    {{
      "week": 1,
      "theme": "tema minggu ini",
      "topics": ["topik1", "topik2"],
      "daily_tasks": {{
        "Senin": "tugas",
        "Selasa": "tugas",
        "Rabu": "tugas",
        "Kamis": "tugas",
        "Jumat": "tugas",
        "Sabtu": "review",
        "Minggu": "istirahat/review ringan"
      }},
      "resources": ["resource1", "resource2"],
      "milestone": "pencapaian target minggu ini"
    }}
  ],
  "tips": ["tip1", "tip2", "tip3"],
  "assessment_schedule": "jadwal evaluasi"
}}

Kembalikan HANYA JSON yang valid, tanpa penjelasan tambahan."""

    response = call_gemini(prompt, system_instruction=system, temperature=0.5)
    # Clean response - remove markdown code blocks if present
    response = response.strip()
    if response.startswith("```"):
        lines = response.split("\n")
        response = "\n".join(lines[1:-1])
    return json.loads(response)


def generate_quiz(subject, topic, num_questions=5, difficulty="medium"):
    """Generate a quiz with multiple choice questions."""
    system = """Kamu adalah SuhailaLearn Quiz Generator.
Buat soal kuis yang berkualitas tinggi, akurat, dan edukatif.
Selalu kembalikan format JSON yang valid."""

    prompt = f"""Buat {num_questions} soal pilihan ganda untuk:
- Mata Pelajaran: {subject}
- Topik: {topic}
- Tingkat Kesulitan: {difficulty}

Format JSON yang harus dikembalikan:
{{
  "subject": "{subject}",
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "id": 1,
      "question": "teks pertanyaan",
      "options": {{
        "A": "pilihan A",
        "B": "pilihan B", 
        "C": "pilihan C",
        "D": "pilihan D"
      }},
      "correct_answer": "A",
      "explanation": "penjelasan mengapa jawaban ini benar"
    }}
  ]
}}

Pastikan soal variatif, mencakup berbagai aspek topik, dan penjelasan yang edukatif.
Kembalikan HANYA JSON yang valid."""

    response = call_gemini(prompt, system_instruction=system, temperature=0.6)
    response = response.strip()
    if response.startswith("```"):
        lines = response.split("\n")
        response = "\n".join(lines[1:-1])
    return json.loads(response)


def analyze_document(content, question=None):
    """Analyze a document and answer questions about it."""
    system = """Kamu adalah SuhailaLearn Document Analyzer.
Analisis dokumen yang diberikan dan bantu siswa memahami isinya.
Berikan ringkasan, poin-poin penting, dan jawab pertanyaan terkait dokumen."""

    if question:
        prompt = f"""Berdasarkan dokumen berikut, jawab pertanyaan ini: {question}

DOKUMEN:
{content[:4000]}

Berikan jawaban yang detail dan referensikan bagian spesifik dari dokumen jika relevan."""
    else:
        prompt = f"""Analisis dokumen berikut dan berikan:
1. Ringkasan utama (3-5 kalimat)
2. Poin-poin kunci (5-10 poin)
3. Konsep-konsep penting yang perlu dipelajari
4. Saran cara belajar dari dokumen ini

DOKUMEN:
{content[:4000]}"""

    return call_gemini(prompt, system_instruction=system)


def generate_document_quiz(content, num_questions=5):
    """Generate quiz questions based on document content."""
    system = """Kamu adalah SuhailaLearn Quiz Generator dari Dokumen.
Buat soal kuis berdasarkan isi dokumen yang diberikan.
Kembalikan format JSON yang valid."""

    prompt = f"""Berdasarkan dokumen berikut, buat {num_questions} soal pilihan ganda:

DOKUMEN:
{content[:3000]}

Format JSON:
{{
  "subject": "Berdasarkan Dokumen",
  "topic": "Konten Dokumen",
  "difficulty": "medium",
  "questions": [
    {{
      "id": 1,
      "question": "pertanyaan",
      "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}},
      "correct_answer": "A",
      "explanation": "penjelasan"
    }}
  ]
}}

Kembalikan HANYA JSON yang valid."""

    response = call_gemini(prompt, temperature=0.5)
    response = response.strip()
    if response.startswith("```"):
        lines = response.split("\n")
        response = "\n".join(lines[1:-1])
    return json.loads(response)
