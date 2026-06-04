"""SuhailaLearn - Study Plan Routes"""

from flask import Blueprint, request, jsonify, session
import uuid
from gemini_service import generate_study_plan
from storage import save_study_plan, get_study_plans, delete_study_plan, get_or_create_user

study_plan_bp = Blueprint('study_plan', __name__)


def get_session_id():
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        get_or_create_user(session['session_id'])
    return session['session_id']


@study_plan_bp.route('/api/study-plan/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        subject = data.get('subject', '').strip()
        duration_weeks = int(data.get('duration_weeks', 4))
        level = data.get('level', 'beginner')
        goals = data.get('goals', '').strip()
        session_id = get_session_id()

        if not subject:
            return jsonify({"error": "Mata pelajaran harus diisi"}), 400

        duration_weeks = min(max(duration_weeks, 1), 12)
        plan_data = generate_study_plan(subject, duration_weeks, level, goals)
        plan_id = save_study_plan(session_id, subject, duration_weeks, plan_data)

        return jsonify({
            "success": True,
            "plan_id": plan_id,
            "plan": plan_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@study_plan_bp.route('/api/study-plan/list', methods=['GET'])
def list_plans():
    session_id = get_session_id()
    plans = get_study_plans(session_id)
    # Return without full plan data for listing
    summary = [{
        "id": p["id"],
        "subject": p["subject"],
        "duration_weeks": p["duration_weeks"],
        "created_at": p["created_at"],
        "status": p.get("status", "active")
    } for p in plans]
    return jsonify({"plans": summary})


@study_plan_bp.route('/api/study-plan/<plan_id>', methods=['GET'])
def get_plan(plan_id):
    session_id = get_session_id()
    plans = get_study_plans(session_id)
    for plan in plans:
        if plan["id"] == plan_id:
            return jsonify({"plan": plan})
    return jsonify({"error": "Rencana belajar tidak ditemukan"}), 404


@study_plan_bp.route('/api/study-plan/<plan_id>', methods=['DELETE'])
def delete_plan(plan_id):
    session_id = get_session_id()
    success = delete_study_plan(session_id, plan_id)
    if success:
        return jsonify({"success": True})
    return jsonify({"error": "Gagal menghapus rencana belajar"}), 404
