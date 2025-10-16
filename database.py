import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

DATABASE_NAME = 'wellbot_users.db'
@contextmanager
def get_db_connection():
    """Provides a transactional database connection."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
def add_user(username, email, password_hash, role, age, language, created_at, secret_key=None):
    """Adds a new user with an 'active' status."""
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            INSERT INTO users (username, email, password_hash, role, age, language, created_at, secret_key, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
        ''', (username, email, password_hash, role, age, language, created_at, secret_key))
        conn.commit()
        return c.lastrowid

def get_user_by_email(email):
    """Retrieves an active user by their email."""
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT * FROM users WHERE email = ? AND status = 'active'", (email,)).fetchone()

def get_user_by_id(user_id):
    """Retrieves a user by their ID."""
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()

def update_user_login_time(user_id):
    """Updates the last login timestamp for a user."""
    with get_db_connection() as conn:
        last_login_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.cursor().execute('UPDATE users SET last_login = ? WHERE id = ?', (last_login_time, user_id))
        conn.commit()

def update_user_language(user_id, language):
    """Updates a user's language preference."""
    with get_db_connection() as conn:
        conn.cursor().execute('UPDATE users SET language = ? WHERE id = ?', (language, user_id))
        conn.commit()

def update_user_status(user_id, status):
    """Updates a user's status (e.g., 'active', 'inactive')."""
    with get_db_connection() as conn:
        conn.cursor().execute('UPDATE users SET status = ? WHERE id = ?', (status, user_id))
        conn.commit()

def get_all_users(search_term=None):
    """Gets all users, with an optional search filter for the admin panel."""
    with get_db_connection() as conn:
        c = conn.cursor()
        if search_term:
            query = f"%{search_term}%"
            c.execute("SELECT id, username, email, last_login FROM users WHERE username LIKE ? OR email LIKE ?", (query, query))
        else:
            c.execute('SELECT id, username, email, last_login FROM users ORDER BY created_at DESC')
        return c.fetchall()
def get_kb_entry_by_keyword(query, language='EN'):
    with get_db_connection() as conn:
        c = conn.cursor()
        keywords_column = 'keywords_hi' if language == 'HI' else 'keywords'
        c.execute(f'SELECT id, {keywords_column} FROM knowledge_base WHERE {keywords_column} IS NOT NULL')
        all_keywords_rows = c.fetchall()
        best_match_id, longest_match_len = None, 0
        normalized_query = query.strip().lower() if language == 'EN' else query.strip()
        for row in all_keywords_rows:
            keywords = [kw.strip() for kw in (row[keywords_column] or "").split(',')]
            for keyword in keywords:
                normalized_keyword = keyword.lower() if language == 'EN' else keyword
                if normalized_keyword and normalized_keyword in normalized_query and len(normalized_keyword) > longest_match_len:
                    longest_match_len = len(normalized_keyword)
                    best_match_id = row['id']
        if best_match_id:
            return c.execute('SELECT * FROM knowledge_base WHERE id = ?', (best_match_id,)).fetchone()
    return None

def get_all_kb_entries(search_term=None):
    with get_db_connection() as conn:
        c = conn.cursor()
        if search_term:
            query = f"%{search_term}%"
            c.execute("SELECT * FROM knowledge_base WHERE title LIKE ? OR content LIKE ? OR keywords LIKE ?", (query, query, query))
        else:
            c.execute('SELECT * FROM knowledge_base ORDER BY category, title')
        return c.fetchall()

def add_kb_entry(category, title, content, language, keywords, keywords_hi, response, response_hi):
    with get_db_connection() as conn:
        conn.cursor().execute('''
            INSERT INTO knowledge_base (category, title, content, language, keywords, keywords_hi, response, response_hi, views)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)
        ''', (category, title, content, language, keywords, keywords_hi, response, response_hi))
        conn.commit()

def update_kb_entry(entry_id, category, title, content, language, keywords, keywords_hi, response, response_hi):
    with get_db_connection() as conn:
        conn.cursor().execute('''
            UPDATE knowledge_base
            SET category = ?, title = ?, content = ?, language = ?, keywords = ?, keywords_hi = ?, response = ?, response_hi = ?
            WHERE id = ?
        ''', (category, title, content, language, keywords, keywords_hi, response, response_hi, entry_id))
        conn.commit()

def delete_kb_entry(entry_id):
    with get_db_connection() as conn:
        conn.cursor().execute('DELETE FROM knowledge_base WHERE id = ?', (entry_id,))
        conn.commit()

def increment_kb_view_count(entry_id):
    with get_db_connection() as conn:
        conn.cursor().execute('UPDATE knowledge_base SET views = views + 1 WHERE id = ?', (entry_id,))
        conn.commit()
def add_chat_history(user_id, query, response, kb_id=None):
    """Adds a chat message to history, now including the related knowledge base ID."""
    with get_db_connection() as conn:
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.cursor().execute('''
            INSERT INTO chatbot_history (user_id, query, response, timestamp, kb_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, query, response, timestamp, kb_id))
        conn.commit()

def get_user_chat_history(user_id):
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT * FROM chatbot_history WHERE user_id = ? ORDER BY timestamp DESC', (user_id,)).fetchall()

def get_all_chat_history():
     with get_db_connection() as conn:
        return conn.cursor().execute('SELECT ch.query, ch.response, ch.timestamp, u.email FROM chatbot_history ch JOIN users u ON ch.user_id = u.id ORDER BY ch.timestamp DESC').fetchall()

def add_feedback(user_id, query, response, feedback_type, comment=None):
    """Adds user feedback, automatically finding the related kb_id from chat history."""
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT kb_id FROM chatbot_history WHERE user_id = ? AND query = ? ORDER BY timestamp DESC LIMIT 1", (user_id, query))
        result = c.fetchone()
        kb_id = result['kb_id'] if result else None
        
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        c.execute('''
            INSERT INTO feedback (user_id, query, response, feedback_type, comment, timestamp, kb_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, query, response, feedback_type, comment, timestamp, kb_id))
        conn.commit()

def get_all_feedback():
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT f.*, u.email FROM feedback f JOIN users u ON f.user_id = u.id ORDER BY f.timestamp DESC').fetchall()

def get_user_feedback_history(user_id):
    """Gets all feedback submitted by a specific user."""
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT * FROM feedback WHERE user_id = ? ORDER BY timestamp DESC', (user_id,)).fetchall()
def log_failed_query(query):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('SELECT * FROM failed_queries WHERE query = ?', (query,))
        entry = c.fetchone()
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if entry:
            c.execute('UPDATE failed_queries SET count = count + 1, last_asked = ? WHERE query = ?', (timestamp, query))
        else:
            c.execute('INSERT INTO failed_queries (query, count, last_asked) VALUES (?, 1, ?)', (query, timestamp))
        conn.commit()

def get_all_failed_queries():
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT * FROM failed_queries ORDER BY count DESC, last_asked DESC').fetchall()
def add_wellness_log(user_id, mood, sleep, stress, log_date):
    with get_db_connection() as conn:
        conn.cursor().execute('INSERT INTO wellness_logs (user_id, mood, sleep_quality, stress_level, log_date) VALUES (?, ?, ?, ?, ?)',
                              (user_id, mood, sleep, stress, log_date))
        conn.commit()

def get_latest_wellness_log(user_id):
    with get_db_connection() as conn:
        return conn.cursor().execute('SELECT * FROM wellness_logs WHERE user_id = ? ORDER BY log_date DESC LIMIT 1', (user_id,)).fetchone()

def add_user_goal(user_id, description):
    with get_db_connection() as conn:
        conn.cursor().execute("INSERT INTO user_goals (user_id, description, status, created_at) VALUES (?, ?, 'active', ?)",
                              (user_id, description, datetime.now()))
        conn.commit()

def get_user_goals(user_id):
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT * FROM user_goals WHERE user_id = ? AND status = 'active' ORDER BY created_at DESC", (user_id,)).fetchall()

def complete_user_goal(goal_id):
    with get_db_connection() as conn:
        conn.cursor().execute("UPDATE user_goals SET status = 'completed' WHERE id = ?", (goal_id,))
        conn.commit()

def delete_user_goal(goal_id):
     with get_db_connection() as conn:
        conn.cursor().execute("DELETE FROM user_goals WHERE id = ?", (goal_id,))
        conn.commit()
def get_user_count():
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT COUNT(*) FROM users WHERE status = 'active'").fetchone()[0]

def get_active_user_count():
    thirty_days_ago = datetime.now() - timedelta(days=30)
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT COUNT(DISTINCT id) FROM users WHERE last_login >= ?", (thirty_days_ago,)).fetchone()[0]

def get_new_user_count_last_n_days(days):
    start_date = datetime.now() - timedelta(days=days)
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT COUNT(*) FROM users WHERE created_at >= ?", (start_date,)).fetchone()[0]

def get_feedback_count():
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT COUNT(*) FROM feedback").fetchone()[0]

def get_positive_feedback_count():
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT COUNT(*) FROM feedback WHERE feedback_type = 'positive'").fetchone()[0]

def get_query_counts_by_day(days):
    start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d %H:%M:%S')
    with get_db_connection() as conn:
        return conn.cursor().execute("""
            SELECT STRFTIME('%Y-%m-%d', timestamp) as date, COUNT(*) as count
            FROM chatbot_history
            WHERE timestamp >= ?
            GROUP BY date ORDER BY date ASC
        """, (start_date,)).fetchall()

def get_top_kb_entries_by_views(limit):
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT title, views FROM knowledge_base ORDER BY views DESC LIMIT ?", (limit,)).fetchall()

def get_top_failed_queries(limit):
    with get_db_connection() as conn:
        return conn.cursor().execute("SELECT query, count FROM failed_queries ORDER BY count DESC LIMIT ?", (limit,)).fetchall()

def get_top_articles_by_negative_feedback(limit):
    with get_db_connection() as conn:
        return conn.cursor().execute("""
            SELECT k.title, COUNT(f.id) as negative_feedback_count
            FROM feedback f
            JOIN knowledge_base k ON f.kb_id = k.id
            WHERE f.feedback_type = 'negative'
            GROUP BY k.id
            ORDER BY negative_feedback_count DESC
            LIMIT ?
        """, (limit,)).fetchall()
def get_user_recent_topics(user_id, limit):
    with get_db_connection() as conn:
        return conn.cursor().execute("""
            SELECT DISTINCT k.category
            FROM chatbot_history c
            JOIN knowledge_base k ON c.kb_id = k.id
            WHERE c.user_id = ? AND c.kb_id IS NOT NULL
            ORDER BY c.timestamp DESC
            LIMIT ?
        """, (user_id, limit)).fetchall()

def get_user_most_viewed_articles(user_id, limit):
    with get_db_connection() as conn:
        return conn.cursor().execute("""
            SELECT k.id, k.title, COUNT(c.id) as view_count
            FROM chatbot_history c
            JOIN knowledge_base k ON c.kb_id = k.id
            WHERE c.user_id = ? AND c.kb_id IS NOT NULL
            GROUP BY k.id
            ORDER BY view_count DESC
            LIMIT ?
        """, (user_id, limit)).fetchall()

def get_article_recommendations(user_id, limit):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT k.category
            FROM chatbot_history ch
            JOIN knowledge_base k ON ch.kb_id = k.id
            WHERE ch.user_id = ? AND ch.kb_id IS NOT NULL
            GROUP BY k.category
            ORDER BY COUNT(ch.id) DESC
            LIMIT 1
        """, (user_id,))
        top_category = c.fetchone()
        
        if not top_category:
            return []
        return c.execute("""
            SELECT id, title
            FROM knowledge_base
            WHERE category = ? AND id NOT IN (
                SELECT DISTINCT kb_id FROM chatbot_history WHERE user_id = ? AND kb_id IS NOT NULL
            )
            ORDER BY views DESC
            LIMIT ?
        """, (top_category['category'], user_id, limit)).fetchall()