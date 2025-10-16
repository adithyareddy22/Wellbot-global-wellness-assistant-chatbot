import bcrypt
from datetime import datetime, timedelta
import database as db

def register_user(username, email, password, role, age, language):
    """Registers a new user, hashes their password, and stores them in the database."""
    try:
        if db.get_user_by_email(email):
            return None, "Registration failed. This email may already be in use."
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12))
        created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        user_id = db.add_user(username, email, hashed_password, role, age, language, created_at)
        return user_id, "Account created successfully! Please log in."
    except Exception as e:
        return None, f"An error occurred: {e}"

def verify_user_login(email, password, role_required, secret_key=None):
    """Verifies user credentials, role, and updates their last login time."""
    user = db.get_user_by_email(email)
    if not user or user['status'] == 'inactive':
        return None, "Invalid email or password for this role."
    if user['role'] != role_required:
        return None, "Invalid email or password for this role."
    if role_required == 'admin' and user['secret_key'] != secret_key:
        return None, "Invalid admin secret key."
    password_hash_from_db = user['password_hash']
    if isinstance(password_hash_from_db, str):
        password_hash_from_db = password_hash_from_db.encode('utf-8')

    if bcrypt.checkpw(password.encode('utf-8'), password_hash_from_db):
        db.update_user_login_time(user['id']) # New feature: track login time
        return dict(user), "Login successful! Welcome."
    else:
        return None, "Invalid email or password for this role."

def update_user_language_preference(user_id, language_code):
    """Updates the user's preferred language."""
    db.update_user_language(user_id, language_code)

def get_all_users(search_term=None):
    """Retrieves all users for the admin user management panel."""
    return db.get_all_users(search_term)

def deactivate_user(user_id):
    """Sets a user's status to inactive."""
    db.update_user_status(user_id, 'inactive')

def get_chatbot_response(user_id, query, user_language='EN'):
    """
    Gets a response from the knowledge base or logs a failed query.
    Also logs the successful interaction for analytics.
    """
    entry = db.get_kb_entry_by_keyword(query, user_language)
    response_text = ""
    kb_id = None
    if entry:
        kb_id = entry['id']
        response_column = 'response' if user_language == 'EN' else 'response_hi'
        response_text = entry[response_column]
        if not response_text: # Fallback to English if Hindi response is missing
            response_text = entry['response']
        db.increment_kb_view_count(entry['id'])
    else:
        db.log_failed_query(query)
        response_text = "I'm sorry, I don't have information on that. I've logged your query for our team to review." if user_language == 'EN' else "मुझे खेद है, मेरे पास उस पर जानकारी नहीं है। मैंने आपकी क्वेरी को हमारी टीम के लिए लॉग कर लिया है।"
    db.add_chat_history(user_id, query, response_text, kb_id)
    return response_text, kb_id

def get_history_for_user(user_id):
    """Gets the chat history for a specific user."""
    return db.get_user_chat_history(user_id)

def get_history_for_admin():
    """Gets all chat history for the admin panel."""
    return db.get_all_chat_history()

def log_wellness_metric(user_id, mood, sleep, stress):
    """Logs the user's daily wellness metrics."""
    db.add_wellness_log(user_id, mood, sleep, stress, datetime.now())

def get_latest_wellness_log(user_id):
    """Gets the most recent wellness log for personalized greetings."""
    return db.get_latest_wellness_log(user_id)

def get_user_dashboard_data(user_id):
    """Aggregates all necessary data for the user's personalized dashboard."""
    data = {
        'recent_topics': db.get_user_recent_topics(user_id, limit=5),
        'top_articles': db.get_user_most_viewed_articles(user_id, limit=3),
        'recommendations': db.get_article_recommendations(user_id, limit=3)
    }
    return data

def set_user_goal(user_id, description):
    """Creates a new wellness goal for the user."""
    db.add_user_goal(user_id, description)

def get_user_goals(user_id):
    """Retrieves all active goals for a user."""
    return db.get_user_goals(user_id)

def update_goal_progress(goal_id):
    """Increments the progress of a specific goal."""
    db.complete_user_goal(goal_id) 

def delete_user_goal(goal_id):
    """Deletes a user's goal."""
    db.delete_user_goal(goal_id)

def save_feedback(user_id, query, response, feedback_type, comment=None):
    """Saves user feedback to the database."""
    db.add_feedback(user_id, query, response, feedback_type, comment)

def get_feedback_for_user(user_id):
    """Gets feedback history for a specific user."""
    return db.get_user_feedback_history(user_id)

def get_feedback_for_admin():
    """Gets all feedback for the admin panel."""
    return db.get_all_feedback()

def get_dashboard_analytics():
    """
    Gathers and calculates all advanced metrics for the admin dashboard.
    This is the new, upgraded analytics function.
    """
    total_users = db.get_user_count()
    active_users = db.get_active_user_count()
    total_feedback = db.get_feedback_count()
    positive_feedback = db.get_positive_feedback_count()

    engagement_rate = (active_users / total_users) * 100 if total_users > 0 else 0
    positive_ratio = (positive_feedback / total_feedback) if total_feedback > 0 else 0

    stats = {
        'engagement_rate': engagement_rate,
        'positive_feedback_ratio': positive_ratio,
        'new_users_7_days': db.get_new_user_count_last_n_days(7),
        'queries_over_time': db.get_query_counts_by_day(30),
        'top_viewed_topics': db.get_top_kb_entries_by_views(5),
        'top_failed_queries': db.get_top_failed_queries(5),
        'top_negative_feedback_articles': db.get_top_articles_by_negative_feedback(5)
    }
    return stats
    
def get_failed_queries_for_admin():
    """Gets all failed queries for the dedicated admin tab."""
    return db.get_all_failed_queries()

def get_kb_entries_for_admin(search_term=None):
    """Gets all KB entries for the admin panel, with optional search."""
    return db.get_all_kb_entries(search_term)

def add_new_kb_entry(category, title, content, language, keywords_en, keywords_hi, response_en, response_hi):
    """Adds a new entry to the knowledge base."""
    db.add_kb_entry(category, title, content, language, keywords_en, keywords_hi, response_en, response_hi)

def update_existing_kb_entry(entry_id, category, title, content, language, keywords_en, keywords_hi, response_en, response_hi):
    """Updates an existing knowledge base entry."""
    db.update_kb_entry(entry_id, category, title, content, language, keywords_en, keywords_hi, response_en, response_hi)

def delete_existing_kb_entry(entry_id):
    """Deletes an entry from the knowledge base."""
    db.delete_kb_entry(entry_id)