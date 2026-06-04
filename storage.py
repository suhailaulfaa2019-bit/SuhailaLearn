"""
SuhailaLearn - JSON Data Storage Manager
Handles all data persistence using JSON files
"""

import json
import os
import uuid
from datetime import datetime
from config import (DATA_DIR, USERS_FILE, CHAT_HISTORY_FILE,
                    STUDY_PLANS_FILE, QUIZ_RESULTS_FILE, DOCUMENTS_FILE)


def ensure_data_dir():
    """Ensure data directory and all JSON files exist."""
    os.makedirs(DATA_DIR, exist_ok=True)
    for filepath in [USERS_FILE, CHAT_HISTORY_FILE, STUDY_PLANS_FILE, QUIZ_RESULTS_FILE, DOCUMENTS_FILE]:
        if not os.path.exists(filepath):
            with open(filepath, 'w') as f:
                json.dump({}, f, indent=2)


def load_json(filepath):
    """Load data from a JSON file."""
    ensure_data_dir()
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return {}


def save_json(filepath, data):
    """Save data to a JSON file."""
    ensure_data_dir()
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ============================================================
# USER MANAGEMENT
# ============================================================

def get_or_create_user(session_id):
    """Get or create a user session."""
    users = load_json(USERS_FILE)
    if session_id not in users:
        users[session_id] = {
            "id": session_id,
            "created_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat(),
            "total_sessions": 1,
            "subjects_studied": [],
            "total_quizzes": 0,
            "total_questions_asked": 0,
        }
    else:
        users[session_id]["last_active"] = datetime.now().isoformat()
        users[session_id]["total_sessions"] = users[session_id].get("total_sessions", 0) + 1
    save_json(USERS_FILE, users)
    return users[session_id]


def update_user_stats(session_id, stat_key, increment=1):
    """Update a user statistic."""
    users = load_json(USERS_FILE)
    if session_id in users:
        users[session_id][stat_key] = users[session_id].get(stat_key, 0) + increment
        save_json(USERS_FILE, users)


def get_user_stats(session_id):
    """Get user statistics."""
    users = load_json(USERS_FILE)
    return users.get(session_id, {})


# ============================================================
# CHAT HISTORY
# ============================================================

def save_chat_message(session_id, role, message, subject=None):
    """Save a chat message to history."""
    history = load_json(CHAT_HISTORY_FILE)
    if session_id not in history:
        history[session_id] = []
    history[session_id].append({
        "id": str(uuid.uuid4()),
        "role": role,
        "message": message,
        "subject": subject,
        "timestamp": datetime.now().isoformat()
    })
    # Keep only last 100 messages per session
    history[session_id] = history[session_id][-100:]
    save_json(CHAT_HISTORY_FILE, history)


def get_chat_history(session_id, limit=20):
    """Get chat history for a session."""
    history = load_json(CHAT_HISTORY_FILE)
    messages = history.get(session_id, [])
    return messages[-limit:]


def clear_chat_history(session_id):
    """Clear chat history for a session."""
    history = load_json(CHAT_HISTORY_FILE)
    history[session_id] = []
    save_json(CHAT_HISTORY_FILE, history)


# ============================================================
# STUDY PLANS
# ============================================================

def save_study_plan(session_id, subject, duration_weeks, plan_data):
    """Save a generated study plan."""
    plans = load_json(STUDY_PLANS_FILE)
    if session_id not in plans:
        plans[session_id] = []
    plan_id = str(uuid.uuid4())
    plans[session_id].append({
        "id": plan_id,
        "subject": subject,
        "duration_weeks": duration_weeks,
        "plan": plan_data,
        "created_at": datetime.now().isoformat(),
        "status": "active"
    })
    save_json(STUDY_PLANS_FILE, plans)
    return plan_id


def get_study_plans(session_id):
    """Get all study plans for a session."""
    plans = load_json(STUDY_PLANS_FILE)
    return plans.get(session_id, [])


def delete_study_plan(session_id, plan_id):
    """Delete a specific study plan."""
    plans = load_json(STUDY_PLANS_FILE)
    if session_id in plans:
        plans[session_id] = [p for p in plans[session_id] if p["id"] != plan_id]
        save_json(STUDY_PLANS_FILE, plans)
        return True
    return False


# ============================================================
# QUIZ RESULTS
# ============================================================

def save_quiz_result(session_id, subject, score, total, questions_data):
    """Save a quiz result."""
    results = load_json(QUIZ_RESULTS_FILE)
    if session_id not in results:
        results[session_id] = []
    result_id = str(uuid.uuid4())
    results[session_id].append({
        "id": result_id,
        "subject": subject,
        "score": score,
        "total": total,
        "percentage": round((score / total) * 100, 1) if total > 0 else 0,
        "questions": questions_data,
        "timestamp": datetime.now().isoformat()
    })
    save_json(QUIZ_RESULTS_FILE, results)
    update_user_stats(session_id, "total_quizzes")
    return result_id


def get_quiz_results(session_id):
    """Get all quiz results for a session."""
    results = load_json(QUIZ_RESULTS_FILE)
    return results.get(session_id, [])


def get_quiz_analytics(session_id):
    """Get quiz performance analytics."""
    results = get_quiz_results(session_id)
    if not results:
        return {"total": 0, "average": 0, "best": 0, "subjects": {}}
    
    total = len(results)
    avg = sum(r["percentage"] for r in results) / total
    best = max(r["percentage"] for r in results)
    
    subjects = {}
    for r in results:
        subj = r["subject"]
        if subj not in subjects:
            subjects[subj] = {"count": 0, "avg": 0, "scores": []}
        subjects[subj]["count"] += 1
        subjects[subj]["scores"].append(r["percentage"])
    
    for subj in subjects:
        scores = subjects[subj]["scores"]
        subjects[subj]["avg"] = round(sum(scores) / len(scores), 1)
        del subjects[subj]["scores"]
    
    return {"total": total, "average": round(avg, 1), "best": best, "subjects": subjects}


# ============================================================
# DOCUMENTS
# ============================================================

def save_document(session_id, filename, content, file_path):
    """Save document metadata and content."""
    docs = load_json(DOCUMENTS_FILE)
    if session_id not in docs:
        docs[session_id] = []
    doc_id = str(uuid.uuid4())
    docs[session_id].append({
        "id": doc_id,
        "filename": filename,
        "content_preview": content[:500] + "..." if len(content) > 500 else content,
        "content": content,
        "file_path": file_path,
        "uploaded_at": datetime.now().isoformat(),
        "size": len(content)
    })
    save_json(DOCUMENTS_FILE, docs)
    return doc_id


def get_documents(session_id):
    """Get all documents for a session (without full content)."""
    docs = load_json(DOCUMENTS_FILE)
    session_docs = docs.get(session_id, [])
    return [{k: v for k, v in d.items() if k != "content"} for d in session_docs]


def get_document_content(session_id, doc_id):
    """Get full content of a specific document."""
    docs = load_json(DOCUMENTS_FILE)
    session_docs = docs.get(session_id, [])
    for doc in session_docs:
        if doc["id"] == doc_id:
            return doc.get("content", "")
    return None


def delete_document(session_id, doc_id):
    """Delete a document."""
    docs = load_json(DOCUMENTS_FILE)
    if session_id in docs:
        docs[session_id] = [d for d in docs[session_id] if d["id"] != doc_id]
        save_json(DOCUMENTS_FILE, docs)
        return True
    return False
