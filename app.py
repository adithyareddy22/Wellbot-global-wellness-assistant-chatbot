import streamlit as st
from datetime import datetime
import backend as be
from translations import translate
import plotly.express as px
import pandas as pd
import plotly.graph_objects as go
st.set_page_config(
    page_title="Wellbot - AI Health Assistant",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed"
)
def init_session_state():
    defaults = {
        'logged_in': False,
        'user_info': None,
        'current_page': "Login",
        'login_mode': "user",
        'language': "en",
        'chat_messages': [],
        'show_add_modal': False,
        'show_edit_modal': False,
        'edit_entry': None,
        'feedback_entry_id': None
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

init_session_state()
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');
        .main > div { padding: 0 !important; }
        .main { background: linear-gradient(135deg, #a8e6cf 0%, #7fcdcd 30%, #81c784 60%, #aed581 100%); min-height: 100vh; font-family: 'Poppins', sans-serif; }
        footer {visibility: hidden;}
        header {visibility: hidden;}
        .stDeployButton {display: none;}
        .navbar { background: rgba(255, 255, 255, 0.95); backdrop-filter: blur(20px); border: none; border-radius: 0 0 30px 30px; padding: 1.5rem 2rem; margin-bottom: 2rem; box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1); }
        .nav-title { font-size: 2.2rem; font-weight: 800; background: linear-gradient(135deg, #2e7d32 0%, #388e3c 50%, #43a047 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; margin: 0; display: inline-flex; align-items: center; gap: 0.5rem; }
        .nav-subtitle { color: #4a4a4a; font-size: 0.9rem; font-weight: 500; margin-top: 0.2rem; }
        .main-container { max-width: 1400px; margin: 0 auto; padding: 0 2rem; }
        .auth-card, .dashboard-card { background: rgba(255, 255, 255, 0.98); backdrop-filter: blur(20px); border-radius: 30px; padding: 3rem; box-shadow: 0 30px 60px rgba(0,0,0,0.15); border: 1px solid rgba(255,255,255,0.3); margin: 2rem auto; max-width: 500px; animation: slideUp 0.6s ease-out; }
        .dashboard-card { max-width: 1200px; padding: 2rem; }
        .card-title { color: #2e7d32; font-size: 2.2rem; font-weight: 700; text-align: center; margin-bottom: 2rem; background: linear-gradient(135deg, #2e7d32 0%, #43a047 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
        .stButton > button { background: linear-gradient(135deg, #4caf50 0%, #66bb6a 100%); color: white; border: none; border-radius: 20px; height: 3.5em; width: 100%; font-weight: 600; font-size: 1rem; transition: all 0.3s ease; box-shadow: 0 8px 25px rgba(76, 175, 80, 0.3); }
        .stButton > button:hover { transform: translateY(-3px); box-shadow: 0 12px 35px rgba(76, 175, 80, 0.4); background: linear-gradient(135deg, #66bb6a 0%, #4caf50 100%); }
        
        .stTextInput > div > div > input, .stSelectbox > div > div > div, .stNumberInput > div > div > input, .stTextArea > textarea { 
            background: #f0f2f6; 
            color: #333; 
            border: 2px solid rgba(76, 175, 80, 0.2); 
            border-radius: 15px; 
            padding: 1rem; 
            font-size: 1rem; 
            transition: all 0.3s ease; 
        }
        .stTextInput > div > div > input:focus, .stSelectbox > div > div > div:focus, .stNumberInput > div > div > input:focus, .stTextArea > textarea:focus { border-color: #4caf50; box-shadow: 0 0 0 4px rgba(76, 175, 80, 0.1); }
        
        /* FIX for visibility: Added explicit text color */
        .metric-card { background: rgba(255, 255, 255, 0.98); color: #333; border-radius: 20px; padding: 1.5rem; text-align: center; box-shadow: 0 15px 35px rgba(0,0,0,0.1); border: 1px solid #e0e0e0; }
        .list-item { background: #f7f7f7; color: #333; padding: 1rem; border-radius: 10px; border-left: 4px solid #3b82f6; margin-bottom: 0.5rem; }
        
        .list-item-fail { border-left: 4px solid #f59e0b; }
        .list-item-negative { border-left: 4px solid #ef4444; }
        .history-item { background: white; color: #333; padding: 1.5rem; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 1rem; }
        .failed-query { background: #fef3c7; padding: 1.5rem; border-radius: 10px; border-left: 4px solid #f59e0b; margin-bottom: 1rem; }
        .topic-badge { background-color: #e0e7ff; color: #3730a3; padding: 0.5rem 1rem; border-radius: 20px; display: inline-block; margin: 0.25rem; font-weight: 500;}
        @keyframes slideUp { from { opacity: 0; transform: translateY(30px); } to { opacity: 1; transform: translateY(0); } }
    </style>
""", unsafe_allow_html=True)
def logout():
    st.session_state.logged_in = False
    st.session_state.user_info = None
    st.session_state.current_page = "Login"
    st.session_state.chat_messages = []
    st.rerun()

def create_navbar():
    lang = st.session_state.language
    is_logged_in = st.session_state.logged_in
    
    container = st.container()
    with container:
        if is_logged_in:
            user_info = st.session_state.user_info
            role = user_info['role']
            title = translate('admin_dashboard_title' if role == "admin" else 'welcome_title', lang)
            subtitle = translate('admin_subtitle' if role == "admin" else 'welcome_subtitle', lang)
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f'<h1 class="nav-title">{title}</h1><p class="nav-subtitle">{subtitle}</p>', unsafe_allow_html=True)
            with col2:
                with st.container():
                    st.markdown(f"<div style='text-align: right; font-weight: 600; color: #2e7d32;'>👋 {user_info['username']}</div>", unsafe_allow_html=True)
                    if st.button(f"🚪 {translate('logout', lang)}", use_container_width=True, key="logout_button"):
                        logout()
        else:
            st.markdown(f'<h1 class="nav-title">{translate("welcome_title", lang)}</h1><p class="nav-subtitle">{translate("welcome_subtitle", lang)}</p>', unsafe_allow_html=True)

def create_top_nav():
    lang = st.session_state.language
    pages = {}
    if st.session_state.logged_in and st.session_state.user_info.get('role') == "user":
        pages = {
            "My Wellness Dashboard": translate("dashboard_page", lang),
            "Goal Setting": translate("goal_setting_page", lang),
            "Chatbot": translate("chatbot_page", lang),
            "My History": translate("my_history_page", lang)
        }
        cols = st.columns(len(pages) + 1)
        for i, (page, page_name) in enumerate(pages.items()):
            if cols[i].button(page_name, use_container_width=True, type="primary" if st.session_state.current_page == page else "secondary"):
                st.session_state.current_page = page
                st.rerun()
    elif not st.session_state.logged_in:
        pages = {"Login": "🔑 Login", "Signup": "📝 Sign Up", "About": "ℹ️ About"}
        cols = st.columns(len(pages) + 1)
        for i, (page, page_name) in enumerate(pages.items()):
            if cols[i].button(page_name, use_container_width=True, type="primary" if st.session_state.current_page == page else "secondary"):
                st.session_state.current_page = page
                st.rerun()
    
    lang_label = "हिन्दी" if st.session_state.language == "en" else "English"
    nav_cols_list = st.columns(len(pages) + 1 if pages else 5)
    
    with nav_cols_list[-1]:
        if st.button(lang_label, help="Switch language"):
            new_lang_code = 'hi' if st.session_state.language == "en" else 'en'
            if st.session_state.logged_in:
                be.update_user_language_preference(st.session_state.user_info['id'], new_lang_code.upper())
                st.session_state.user_info['language'] = new_lang_code.upper()
            st.session_state.language = new_lang_code
            st.rerun()
st.markdown(f'<div class="navbar">', unsafe_allow_html=True)
create_navbar()
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="main-container">', unsafe_allow_html=True)
create_top_nav()
if not st.session_state.logged_in:
    if st.session_state.current_page == "Signup":
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown(f'<h2 class="card-title">{translate("user_signup_title", st.session_state.language)}</h2>', unsafe_allow_html=True)
        with st.form("signup_form"):
            username = st.text_input("👤 Username", placeholder="e.g., johndoe")
            email = st.text_input("📧 Email Address", placeholder="your.email@example.com")
            password = st.text_input("🔒 Password", type="password")
            age = st.number_input("🎂 Age", min_value=13, max_value=120, value=25)
            submitted = st.form_submit_button("🚀 Create Account", use_container_width=True)
            if submitted:
                if not all([username, email, password, age]):
                    st.error(translate("fill_all_fields", st.session_state.language))
                elif len(password) < 6:
                    st.error(translate("password_too_short", st.session_state.language))
                else:
                    user_id, message = be.register_user(username, email, password, "user", age, st.session_state.language.upper())
                    if user_id:
                        st.success(message)
                        st.balloons()
                        st.session_state.current_page = "Login"
                        st.rerun()
                    else:
                        st.error(message)
        st.markdown('</div>', unsafe_allow_html=True)

    elif st.session_state.current_page == "Login":
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            if st.button("👤 User Login", use_container_width=True, type="primary" if st.session_state.login_mode == "user" else "secondary"):
                st.session_state.login_mode = "user"
        with col2:
            if st.button("👨‍💼 Admin Login", use_container_width=True, type="primary" if st.session_state.login_mode == "admin" else "secondary"):
                st.session_state.login_mode = "admin"
        
        st.markdown(f'<h2 class="card-title">{translate(f"{st.session_state.login_mode}_login_title", st.session_state.language)}</h2>', unsafe_allow_html=True)
        with st.form("login_form"):
            email = st.text_input("📧 Email Address", placeholder="your.email@example.com")
            password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
            secret_key = None
            if st.session_state.login_mode == "admin":
                secret_key = st.text_input("🔑 Admin Secret Key", type="password", placeholder="Enter admin secret key")
            submitted = st.form_submit_button("🚀 Login", use_container_width=True)
            if submitted:
                if not email or not password:
                    st.error(translate("fill_credentials", st.session_state.language))
                else:
                    user_info, message = be.verify_user_login(email, password, st.session_state.login_mode, secret_key)
                    if user_info:
                        st.success(message)
                        st.session_state.logged_in = True
                        st.session_state.user_info = user_info
                        st.session_state.language = 'hi' if user_info['language'] == 'HI' else 'en'
                        st.session_state.current_page = "My Wellness Dashboard" if user_info['role'] == 'user' else "Analytics Dashboard"
                        st.rerun()
                    else:
                        st.error(message)
        st.markdown('</div>', unsafe_allow_html=True)

    elif st.session_state.current_page == "About":
        st.markdown('<div class="auth-card">', unsafe_allow_html=True)
        st.markdown(f'<h2 class="card-title">{translate("about_title", st.session_state.language)}</h2>', unsafe_allow_html=True)
        st.markdown(translate("about_content", st.session_state.language), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
else:
    user_info = st.session_state.user_info
    lang = st.session_state.language
    if user_info['role'] == 'admin':
        tab_keys = ["analytics_dashboard_tab", "user_management_tab", "knowledge_base_tab", "query_history_tab", "feedback_tab", "failed_queries_tab"]
        tab_names = [translate(key, lang) for key in tab_keys]
        analytics_tab, user_mgmt_tab, kb_tab, history_tab, feedback_tab, failed_tab = st.tabs(tab_names)

        with analytics_tab:
            st.subheader(translate("real_time_analytics", lang))
            stats = be.get_dashboard_analytics()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f"<div class='metric-card'><h4>{translate('user_engagement', lang)}</h4><h3>{stats.get('engagement_rate', 0):.1f}%</h3></div>", unsafe_allow_html=True)
            with col2:
                fig = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = stats.get('positive_feedback_ratio', 0) * 100,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': translate('feedback_ratio', lang)},
                    gauge = {'axis': {'range': [None, 100]}, 'bar': {'color': "#4caf50"}}))
                fig.update_layout(height=200, margin=dict(l=20, r=20, t=50, b=20))
                st.plotly_chart(fig, use_container_width=True)
            with col3:
                st.markdown(f"<div class='metric-card'><h4>{translate('new_users_7_days', lang)}</h4><h3>{stats.get('new_users_7_days', 0)}</h3></div>", unsafe_allow_html=True)
            
            st.divider()
            col1, col2 = st.columns(2)
            with col1:
                st.subheader(translate('top_5_viewed_topics', lang))
                top_viewed = stats.get('top_viewed_topics', [])
                if top_viewed:
                    for item in top_viewed:
                        st.markdown(f"<div class='list-item'><b>{item['title']}</b> ({item['views']} views)</div>", unsafe_allow_html=True)
                else:
                    st.info(translate("no_data_available", lang))

                st.subheader(translate('top_5_failed_queries', lang))
                top_failed = stats.get('top_failed_queries', [])
                if top_failed:
                    for item in top_failed:
                        st.markdown(f"<div class='list-item list-item-fail'><b>\"{item['query']}\"</b> ({item['count']} times)</div>", unsafe_allow_html=True)
                else:
                    st.info(translate("no_data_available", lang))
            
            with col2:
                st.subheader(translate('queries_over_time', lang))
                queries_over_time = stats.get('queries_over_time', [])
                if queries_over_time:
                    df_queries = pd.DataFrame(queries_over_time, columns=['date', 'count'])
                    fig = px.line(df_queries, x='date', y='count', title=translate('daily_query_volume', lang), labels={'date': 'Date', 'count': 'Queries'})
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info(translate("no_data_available", lang))

                st.subheader(translate('top_5_negative_feedback', lang))
                top_negative = stats.get('top_negative_feedback_articles', [])
                if top_negative:
                    for item in top_negative:
                        st.markdown(f"<div class='list-item list-item-negative'><b>{item['title']}</b> ({item['negative_feedback_count']} negative)</div>", unsafe_allow_html=True)
                else:
                    st.info(translate("no_data_available", lang))

        with user_mgmt_tab:
            st.subheader(translate("user_management_tab", lang))
            search_term = st.text_input(translate("search_users", lang), placeholder=translate("search_placeholder", lang))
            all_users = be.get_all_users(search_term)
            
            for user in all_users:
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 3, 2, 2])
                    col1.text(user['username'])
                    col2.text(user['email'])
                    col3.text(f"Last Login: {user['last_login']}")
                    if col4.button("Deactivate", key=f"deact_{user['id']}", type="secondary"):
                        be.deactivate_user(user['id'])
                        st.success(f"User {user['username']} deactivated.")
                        st.rerun()

                    with st.expander(f"View {user['username']}'s History"):
                        st.write("**Chat History**")
                        user_history = be.get_history_for_user(user['id'])
                        for item in user_history:
                            st.markdown(f"**Q:** {item['query']} \n\n **A:** {item['response']}\n\n*({item['timestamp']})*")
                            st.divider()
                        
                        st.write("**Feedback History**")
                        user_feedback = be.get_feedback_for_user(user['id'])
                        for fb in user_feedback:
                            st.write(f"**Query:** {fb['query']} | **Feedback:** {fb['feedback_type']} | **Comment:** {fb['comment']}")
        
        with kb_tab:
            st.subheader(translate("knowledge_base_tab", lang))
            search_query = st.text_input(translate("search_kb", lang))
            if st.button("➕ " + translate("add_kb_entry", lang)):
                st.session_state.show_add_modal = True
                st.session_state.show_edit_modal = False
                st.session_state.edit_entry = None
            
            kb_entries = be.get_kb_entries_for_admin(search_query)
            for entry in kb_entries:
                with st.container():
                    st.markdown(f"**{entry['title']}** (`{entry['category']}`)")
                    st.caption(entry['content'])
                    col1, col2 = st.columns([1, 10])
                    if col1.button("Edit", key=f"edit_{entry['id']}"):
                        st.session_state.edit_entry = dict(entry)
                        st.session_state.show_edit_modal = True
                        st.session_state.show_add_modal = False
                        st.rerun()
                    if col2.button("Delete", key=f"del_{entry['id']}"):
                        be.delete_existing_kb_entry(entry['id'])
                        st.success(f"Deleted entry: {entry['title']}")
                        st.rerun()
                    st.divider()

        with history_tab:
            st.subheader(translate("query_history_tab", lang))
            all_history = be.get_history_for_admin()
            for item in all_history:
                st.markdown(f"""
                <div class='history-item'>
                    <p><span style='color: #6b7280;'>{item['timestamp']}</span> | <strong>{translate('user_email', lang)}:</strong> {item['email']}</p>
                    <p><strong>{translate('query', lang)}:</strong> {item['query']}</p>
                    <p><strong>{translate('response', lang)}:</strong> {item['response']}</p>
                </div>
                """, unsafe_allow_html=True)

        with feedback_tab:
            st.subheader(translate("feedback_tab", lang))
            all_feedback = be.get_feedback_for_admin()
            for item in all_feedback:
                 st.markdown(f"""
                <div class='history-item'>
                    <p><span style='color: #6b7280;'>{item['timestamp']}</span> | <strong>{translate('user_email', lang)}:</strong> {item['email']}</p>
                    <p><strong>{translate('query', lang)}:</strong> {item['query']}</p>
                    <p><strong>Feedback:</strong> {'👍 Positive' if item['feedback_type'] == 'positive' else '👎 Negative'}</p>
                    <p><strong>Comment:</strong> {item['comment'] or 'N/A'}</p>
                </div>
                """, unsafe_allow_html=True)

        with failed_tab:
            st.subheader(translate("unmatched_queries", lang))
            failed_queries = be.get_failed_queries_for_admin()
            for item in failed_queries:
                st.markdown(f"""
                <div class='failed-query'>
                    <p><strong>Query:</strong> "{item['query']}"</p>
                    <p><strong>Count:</strong> {item['count']} | <strong>Last Asked:</strong> {item['last_asked']}</p>
                </div>
                """, unsafe_allow_html=True)
                
        if st.session_state.show_add_modal or st.session_state.show_edit_modal:
            with st.form("kb_form"):
                is_edit = st.session_state.show_edit_modal
                title = translate("edit_entry", lang) if is_edit else translate("add_kb_entry", lang)
                st.subheader(title)
                entry = st.session_state.edit_entry if is_edit else {}
                category = st.text_input("Category", value=entry.get('category', ''))
                kb_title = st.text_input("Title", value=entry.get('title', ''))
                content = st.text_area("Content (Description)", value=entry.get('content', ''), height=100)
                keywords_en = st.text_input("Keywords (EN, comma-separated)", value=entry.get('keywords', ''))
                response_en = st.text_area("Response (EN)", value=entry.get('response', ''), height=150)
                keywords_hi = st.text_input("Keywords (HI, comma-separated)", value=entry.get('keywords_hi', ''))
                response_hi = st.text_area("Response (HI)", value=entry.get('response_hi', ''), height=150)
                language = st.selectbox("Primary Language", ["EN", "HI", "BOTH"], index=["EN", "HI", "BOTH"].index(entry.get('language', 'EN')))
                col1, col2 = st.columns(2)
                if col1.form_submit_button("💾 Save Entry"):
                    if is_edit:
                        be.update_existing_kb_entry(entry['id'], category, kb_title, content, language, keywords_en, keywords_hi, response_en, response_hi)
                        st.success("Entry updated successfully!")
                    else:
                        be.add_new_kb_entry(category, kb_title, content, language, keywords_en, keywords_hi, response_en, response_hi)
                        st.success("Entry added successfully!")
                    st.session_state.show_add_modal = False; st.session_state.show_edit_modal = False; st.session_state.edit_entry = None; st.rerun()
                if col2.form_submit_button("❌ Cancel"):
                    st.session_state.show_add_modal = False; st.session_state.show_edit_modal = False; st.session_state.edit_entry = None; st.rerun()
    else:
        if st.session_state.current_page == "My Wellness Dashboard":
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown(f'<h2 class="card-title">{translate("my_wellness_dashboard_title", lang)}</h2>', unsafe_allow_html=True)
            
            st.subheader(translate('how_are_you_today', lang))
            log_cols = st.columns(3)
            with log_cols[0]:
                mood = st.selectbox(translate('mood', lang), ["", "😊 Excellent", "🙂 Good", "😐 Okay", "😟 Bad", "😥 Terrible"], key="mood_log")
            with log_cols[1]:
                sleep = st.selectbox(translate('sleep_quality', lang), ["", "😴 Excellent", " restful", "😐 Okay", "😟 Poor"], key="sleep_log")
            with log_cols[2]:
                stress = st.selectbox(translate('stress_level', lang), ["", "😌 Low", "😐 Medium", "😥 High"], key="stress_log")
            
            if st.button(translate('log_wellness', lang), use_container_width=True):
                if mood or sleep or stress:
                    be.log_wellness_metric(user_info['id'], mood, sleep, stress)
                    st.toast("Your wellness has been logged!", icon="✅")
                else:
                    st.warning(translate('select_one_metric', lang))

            st.divider()
            dash_cols = st.columns(3)
            user_dashboard_data = be.get_user_dashboard_data(user_info['id'])

            with dash_cols[0]:
                st.subheader(translate('recent_health_topics', lang))
                recent_topics = user_dashboard_data.get('recent_topics', [])
                if recent_topics:
                    for topic_row in recent_topics:
                        st.markdown(f"<div class='topic-badge'>{topic_row['category']}</div>", unsafe_allow_html=True)
                else:
                    st.info(translate('no_recent_topics', lang))
            
            with dash_cols[1]:
                st.subheader(translate('quick_revisit_links', lang))
                top_articles = user_dashboard_data.get('top_articles', [])
                if top_articles:
                    for article in top_articles:
                        if st.button(article['title'], key=f"revisit_{article['id']}", use_container_width=True):
                            st.session_state.chat_messages.append({"role": "user", "content": article['title'], "timestamp": datetime.now()})
                            st.session_state.current_page = "Chatbot"
                            st.rerun()
                else:
                    st.info(translate('no_frequent_articles', lang))

            with dash_cols[2]:
                st.subheader(translate('recommended_for_you', lang))
                recommendations = user_dashboard_data.get('recommendations', [])
                if recommendations:
                    for rec in recommendations:
                        if st.button(rec['title'], key=f"rec_{rec['id']}", use_container_width=True):
                            st.session_state.chat_messages.append({"role": "user", "content": rec['title'], "timestamp": datetime.now()})
                            st.session_state.current_page = "Chatbot"
                            st.rerun()
                else:
                    st.info(translate('no_recommendations', lang))
            
            st.markdown('</div>', unsafe_allow_html=True)

        elif st.session_state.current_page == "Goal Setting":
            st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
            st.markdown(f'<h2 class="card-title">{translate("goal_setting_page", lang)}</h2>', unsafe_allow_html=True)

            with st.form("new_goal_form"):
                st.subheader(translate("set_new_goal", lang))
                goal_desc = st.text_input(translate("goal_description", lang), placeholder=translate("goal_placeholder", lang))
                submitted = st.form_submit_button(translate("add_goal", lang))
                if submitted and goal_desc:
                    be.set_user_goal(user_info['id'], goal_desc)
                    st.success(translate("goal_added", lang))
                    st.rerun()
            
            st.divider()
            st.subheader(translate("your_current_goals", lang))
            user_goals = be.get_user_goals(user_info['id'])
            if not user_goals:
                st.info(translate("no_goals_set", lang))
            else:
                for goal in user_goals:
                    col1, col2, col3 = st.columns([4, 2, 1])
                    with col1:
                        st.write(goal['description'])
                    with col2:
                        if st.button(translate("mark_complete", lang), key=f"complete_{goal['id']}"):
                            be.update_goal_progress(goal['id'])
                            st.rerun()
                    with col3:
                        if st.button("🗑️", key=f"delete_goal_{goal['id']}"):
                            be.delete_user_goal(goal['id'])
                            st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

        elif st.session_state.current_page == "Chatbot":
            st.markdown('<div class="dashboard-card" style="max-width: 900px;">', unsafe_allow_html=True)
            
            latest_log = be.get_latest_wellness_log(user_info['id'])
            if latest_log and not st.session_state.chat_messages:
                greeting = ""
                if 'sleep_quality' in latest_log and latest_log['sleep_quality'] and 'Poor' in latest_log['sleep_quality']:
                    greeting = translate('greeting_poor_sleep', lang)
                elif 'stress_level' in latest_log and latest_log['stress_level'] and 'High' in latest_log['stress_level']:
                    greeting = translate('greeting_high_stress', lang)
                
                if greeting:
                    st.info(greeting)

            for i, msg in enumerate(st.session_state.chat_messages):
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])
                    if msg["role"] == "assistant" and "don't have information" not in msg["content"]:
                        feedback_key_base = f"feedback_{msg['timestamp']}"
                        if st.session_state.get(f'feedback_submitted_{feedback_key_base}'):
                            st.caption("✓ " + translate('feedback_thanks', lang))
                        else:
                            c1, c2, c3 = st.columns([1, 1, 8])
                            if c1.button("👍", key=f"up_{feedback_key_base}"):
                                st.session_state.feedback_entry_id = feedback_key_base; st.session_state.feedback_type = 'positive'
                            if c2.button("👎", key=f"down_{feedback_key_base}"):
                                st.session_state.feedback_entry_id = feedback_key_base; st.session_state.feedback_type = 'negative'
            
            if st.session_state.feedback_entry_id:
                current_msg = next((msg for msg in st.session_state.chat_messages if f"feedback_{msg['timestamp']}" == st.session_state.feedback_entry_id), None)
                if current_msg:
                    with st.form(key=f"comment_form_{st.session_state.feedback_entry_id}"):
                        comment = st.text_area(translate("add_comment", lang), placeholder=translate("comment_placeholder", lang))
                        submitted = st.form_submit_button(translate("submit_feedback", lang))
                        if submitted:
                            be.save_feedback(user_info['id'], current_msg['query'], current_msg['content'], st.session_state.feedback_type, comment)
                            st.toast(translate('feedback_thanks', lang))
                            st.session_state[f'feedback_submitted_{st.session_state.feedback_entry_id}'] = True
                            st.session_state.feedback_entry_id = None
                            st.rerun()

            if prompt := st.chat_input(translate("ask_wellbot", lang)):
                st.session_state.chat_messages.append({"role": "user", "content": prompt, "timestamp": datetime.now()})
                st.rerun()
            
            if st.session_state.chat_messages and st.session_state.chat_messages[-1]["role"] == "user":
                with st.chat_message("user"):
                    st.write(st.session_state.chat_messages[-1]["content"])
                with st.spinner("Wellbot is thinking..."):
                    response, _ = be.get_chatbot_response(user_info['id'], st.session_state.chat_messages[-1]["content"], lang.upper())
                
                response_time = datetime.now()
                st.session_state.chat_messages.append({"role": "assistant", "content": response, "timestamp": response_time, "query": st.session_state.chat_messages[-1]["content"]})
                st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

        elif st.session_state.current_page == "My History":
            st.markdown('<div class="dashboard-card" style="max-width: 900px;">', unsafe_allow_html=True)
            st.markdown(f'<h2 class="card-title">{translate("my_history_title", lang)}</h2>', unsafe_allow_html=True)
            history = be.get_history_for_user(user_info['id'])
            if not history:
                st.info(translate("no_queries", lang))
            for item in history:
                st.markdown(f"""
                <div class='history-item'>
                    <p style='color: #6b7280;'>{item['timestamp']}</p>
                    <p><strong>You:</strong> {item['query']}</p>
                    <p><strong>Wellbot:</strong> {item['response']}</p>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)