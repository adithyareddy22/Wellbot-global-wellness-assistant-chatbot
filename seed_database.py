import sqlite3
import bcrypt
from datetime import datetime

DATABASE_NAME = 'wellbot_users.db'

def seed_database():
    """
    Initializes and seeds the database with the required tables, an admin user,
    sample users, and the knowledge base. This script is safe to run multiple times.
    """
    try:
        conn = sqlite3.connect(DATABASE_NAME)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash BLOB NOT NULL,
                role TEXT DEFAULT 'user',
                status TEXT DEFAULT 'active', -- New: For activating/deactivating users
                age INTEGER,
                language TEXT DEFAULT 'EN',
                created_at TEXT,
                last_login TEXT,
                secret_key TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS wellness_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                mood TEXT,
                sleep_quality TEXT,
                stress_level TEXT,
                log_date TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS user_goals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'active', -- e.g., 'active', 'completed'
                created_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                title TEXT,
                content TEXT,
                language TEXT,
                keywords TEXT,
                keywords_hi TEXT,
                response TEXT,
                response_hi TEXT,
                views INTEGER DEFAULT 0
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS chatbot_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                query TEXT,
                response TEXT,
                timestamp TEXT,
                kb_id INTEGER, -- New: Links to the knowledge_base entry
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (kb_id) REFERENCES knowledge_base(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                query TEXT,
                response TEXT,
                feedback_type TEXT,
                comment TEXT,
                timestamp TEXT,
                kb_id INTEGER, -- New: Links to the knowledge_base entry
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (kb_id) REFERENCES knowledge_base(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS failed_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT UNIQUE,
                count INTEGER,
                last_asked TEXT
            )
        ''')
        c.execute('SELECT COUNT(*) FROM users WHERE username = ?', ('admin',))
        if c.fetchone()[0] == 0:
            hashed_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt(12))
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            c.execute('''
                INSERT INTO users (username, email, password_hash, role, age, language, created_at, secret_key, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active')
            ''', ('admin', 'admin@wellbot.com', hashed_password, 'admin', 30, 'EN', created_at, 'wellbot-2025'))
        users = [
            ('user1', 'user1@example.com', bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt(12)), 'user', 'active', 30, 'EN', '2025-09-01 10:00:00', None),
            ('user2', 'user2@example.com', bcrypt.hashpw('securepass456'.encode('utf-8'), bcrypt.gensalt(12)), 'user', 'active', 25, 'HI', '2025-09-02 12:00:00', None)
        ]
        c.executemany('''
            INSERT OR IGNORE INTO users (username, email, password_hash, role, status, age, language, created_at, secret_key)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', users)
        knowledge_data = [
           {
                "category": "general",
                "title": "Greeting",
                "content": "Hello! How are you today? Your wellness score is {score}, which is great! Ready for some health tips?",
                "language": "EN",
                "keywords": "hi,hello,hey,greetings",
                "keywords_hi": "नमस्ते,हाय,हेलो,अभिवादन",
                "response": "Hello! How are you today? Your wellness score is {score}, which is great! Ready for some health tips?",
                "response_hi": "नमस्ते! आप आज कैसे हैं? आपका वेलनेस स्कोर {score} है, जो शानदार है। कुछ स्वास्थ्य सुझाव चाहिए?",
                "views": 0
            },
            {
                "category": "general",
                "title": "Greeting",
                "content": "Hello! How are you today? Your wellness score is {score}, which is great! Ready for some health tips?",
                "language": "EN",
                "keywords": "hi,hello,hey,greetings",
                "keywords_hi": "नमस्ते,हाय,हेलो,अभिवादन",
                "response": "Hello! How are you today? Your wellness score is {score}, which is great! Ready for some health tips?",
                "response_hi": "नमस्ते! आप आज कैसे हैं? आपका वेलनेस स्कोर {score} है, जो शानदार है। कुछ स्वास्थ्य सुझाव चाहिए?",
                "views": 0
            },
            {
                "category": "general",
                "title": "Farewell",
                "content": "Goodbye! Stay healthy and come back soon!",
                "language": "EN",
                "keywords": "bye,goodbye,see you",
                "keywords_hi": "अलविदा,बाय,फिर मिलेंगे",
                "response": "Goodbye! Stay healthy and come back soon!",
                "response_hi": "अलविदा! स्वस्थ रहें और जल्दी वापस आएं!",
                "views": 0
            },
            {
                "category": "general",
                "title": "About Wellbot",
                "content": "I'm Wellbot, your AI wellness assistant! I'm here to provide health tips and track your wellness journey.",
                "language": "EN",
                "keywords": "who are you,about you,what is wellbot",
                "keywords_hi": "तुम कौन हो,आपके बारे में,वेलबॉट क्या है",
                "response": "I'm Wellbot, your AI wellness assistant! I'm here to provide health tips and track your wellness journey.",
                "response_hi": "मैं वेलबॉट, आपका एआई वेलनेस सहायक हूँ! मैं स्वास्थ्य सुझाव देने और आपके कल्याण यात्रा को ट्रैक करने के लिए हूँ।",
                "views": 0
            },
            {
                "category": "general",
                "title": "Thanks",
                "content": "You're welcome! Happy to help with your wellness journey!",
                "language": "EN",
                "keywords": "thank you,thanks,appreciate",
                "keywords_hi": "धन्यवाद,शुक्रिया,आभार",
                "response": "You're welcome! Happy to help with your wellness journey!",
                "response_hi": "आपका स्वागत है! आपकी कल्याण यात्रा में मदद करके खुशी हुई!",
                "views": 0
            },
            {
                "category": "first_aid",
                "title": "Fever First Aid",
                "content": "First Aid for Fever: Rest and stay hydrated by drinking plenty of water. Take over-the-counter medications like paracetamol or ibuprofen to reduce fever. Apply a cool, damp cloth to the forehead. Consult a doctor if the fever persists beyond 3 days or exceeds 103°F (39.4°C).",
                "language": "EN",
                "keywords": "fever,high temperature,pyrexia",
                "keywords_hi": "बुखार,उच्च तापमान,पायरेक्सिया",
                "response": "First Aid for Fever: Rest and stay hydrated by drinking plenty of water. Take over-the-counter medications like paracetamol or ibuprofen to reduce fever. Apply a cool, damp cloth to the forehead. Consult a doctor if the fever persists beyond 3 days or exceeds 103°F (39.4°C).",
                "response_hi": "बुखार के लिए प्राथमिक उपचार: आराम करें और खूब पानी पीकर हाइड्रेटेड रहें। बुखार कम करने के लिए पैरासिटामोल या इबुप्रोफेन जैसी दवाएं लें। माथे पर ठंडा, नम कपड़ा लगाएं। यदि बुखार 3 दिन से अधिक रहता है या 39.4°C से अधिक है, तो डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "first_aid",
                "title": "Headache First Aid",
                "content": "First Aid for Headache: Rest in a quiet, dark room. Drink water to stay hydrated. Take over-the-counter pain relievers like ibuprofen or paracetamol. Apply a cold or warm compress to the forehead or neck. Consult a doctor if the headache is severe or persistent.",
                "language": "EN",
                "keywords": "headache,head pain,migraine",
                "keywords_hi": "सिरदर्द,सिर में दर्द,माइग्रेन",
                "response": "First Aid for Headache: Rest in a quiet, dark room. Drink water to stay hydrated. Take over-the-counter pain relievers like ibuprofen or paracetamol. Apply a cold or warm compress to the forehead or neck. Consult a doctor if the headache is severe or persistent.",
                "response_hi": "सिरदर्द के लिए प्राथमिक उपचार: शांत, अंधेरे कमरे में आराम करें। हाइड्रेटेड रहने के लिए पानी पिएं। इबुप्रोफेन या पैरासिटामोल जैसी दर्द निवारक दवाएं लें। माथे या गर्दन पर ठंडा या गर्म सेक लगाएं। यदि सिरदर्द गंभीर या लगातार है, तो डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "first_aid",
                "title": "Nausea First Aid",
                "content": "First Aid for Nausea: Sit or lie down in a comfortable position. Sip clear fluids like water or ginger tea. Avoid heavy or greasy foods. Take small, frequent breaths to calm the stomach. Consult a doctor if nausea persists or is accompanied by vomiting.",
                "language": "EN",
                "keywords": "nausea,vomiting,sickness",
                "keywords_hi": "मतली,उल्टी,बीमारी",
                "response": "First Aid for Nausea: Sit or lie down in a comfortable position. Sip clear fluids like water or ginger tea. Avoid heavy or greasy foods. Take small, frequent breaths to calm the stomach. Consult a doctor if nausea persists or is accompanied by vomiting.",
                "response_hi": "मतली के लिए प्राथमिक उपचार: आरामदायक स्थिति में बैठें या लेटें। पानी या अदरक की चाय जैसे पारदर्शी तरल पदार्थ पिएं। भारी या तैलीय भोजन से बचें। पेट को शांत करने के लिए छोटी, बार-बार सांस लें। यदि मतली बनी रहती है या उल्टी के साथ है, तो डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "first_aid",
                "title": "Cough First Aid",
                "content": "First Aid for Cough: Stay hydrated by drinking water or warm tea with honey. Use a humidifier to keep air moist. Take over-the-counter cough syrup or lozenges. Avoid irritants like smoke. Consult a doctor if the cough lasts more than a week or is severe.",
                "language": "EN",
                "keywords": "cough,chronic cough,coughing",
                "keywords_hi": "खांसी,पुरानी खांसी,खांसना",
                "response": "First Aid for Cough: Stay hydrated by drinking water or warm tea with honey. Use a humidifier to keep air moist. Take over-the-counter cough syrup or lozenges. Avoid irritants like smoke. Consult a doctor if the cough lasts more than a week or is severe.",
                "response_hi": "खांसी के लिए प्राथमिक उपचार: पानी या शहद के साथ गर्म चाय पीकर हाइड्रेटेड रहें। हवा को नम रखने के लिए ह्यूमिडिफायर का उपयोग करें। कफ सिरप या लोजेंज लें। धुएं जैसे चिड़चिड़ाहट से बचें। यदि खांसी एक सप्ताह से अधिक रहती है या गंभीर है, तो डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "first_aid",
                "title": "Sore Throat First Aid",
                "content": "First Aid for Sore Throat: Gargle with warm salt water (1 tsp salt in 8 oz water). Drink warm fluids like tea with honey. Use throat lozenges or over-the-counter sprays. Avoid irritants like smoke. Consult a doctor if the sore throat persists beyond 3 days.",
                "language": "EN",
                "keywords": "sore throat,throat pain,pharyngitis",
                "keywords_hi": "गले में खराश,गले का दर्द,फैरिन्जाइटिस",
                "response": "First Aid for Sore Throat: Gargle with warm salt water (1 tsp salt in 8 oz water). Drink warm fluids like tea with honey. Use throat lozenges or over-the-counter sprays. Avoid irritants like smoke. Consult a doctor if the sore throat persists beyond 3 days.",
                "response_hi": "गले में खराश के लिए प्राथमिक उपचार: गर्म नमक पानी (8 औंस पानी में 1 चम्मच नमक) से गरारे करें। शहद के साथ गर्म चाय जैसे तरल पदार्थ पिएं। थ्रोट लोजेंज या स्प्रे का उपयोग करें। धुएं जैसे चिड़चिड़ाहट से बचें। यदि गले की खराश 3 दिन से अधिक रहती है, तो डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Malaria Info",
                "content": "Malaria is a disease caused by a parasite, spread by mosquito bites. Symptoms: fever, chills, headache, nausea. Tips: Use mosquito nets, repellents, and consult a doctor for antimalarial drugs.",
                "language": "EN",
                "keywords": "malaria,plasmodium,malaria symptoms",
                "keywords_hi": "मलेरिया,प्लास्मोडियम,मलेरिया के लक्षण",
                "response": "Malaria is a disease caused by a parasite, spread by mosquito bites. Symptoms: fever, chills, headache, nausea. Tips: Use mosquito nets, repellents, and consult a doctor for antimalarial drugs.",
                "response_hi": "मलेरिया एक परजीवी के कारण होने वाला रोग है, जो मच्छरों के काटने से फैलता है। लक्षण: बुखार, ठंड, सिरदर्द, मतली। टिप्स: मच्छरदानी, कीटनाशक, और डॉक्टर से मलेरिया रोधी दवाएं लें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Diabetes Info",
                "content": "Diabetes is a chronic condition affecting blood sugar levels. Symptoms: thirst, frequent urination, fatigue. Tips: Monitor blood sugar, eat a balanced diet, exercise regularly, consult a doctor.",
                "language": "EN",
                "keywords": "diabetes,sugar,high blood sugar",
                "keywords_hi": "मधुमेह,चीनी,उच्च रक्त शर्करा",
                "response": "Diabetes is a chronic condition affecting blood sugar levels. Symptoms: thirst, frequent urination, fatigue. Tips: Monitor blood sugar, eat a balanced diet, exercise regularly, consult a doctor.",
                "response_hi": "मधुमेह एक पुरानी स्थिति है जो रक्त शर्करा को प्रभावित करती है। लक्षण: प्यास, बार-बार पेशाब, थकान। टिप्स: रक्त शर्करा की निगरानी, संतुलित आहार, नियमित व्यायाम, डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Flu Info",
                "content": "Flu is a viral infection causing fever, cough, and fatigue. Tips: Rest, stay hydrated, consider antiviral medication, consult a doctor.",
                "language": "EN",
                "keywords": "flu,influenza,flu symptoms",
                "keywords_hi": "फ्लू,इन्फ्लुएंजा,फ्लू के लक्षण",
                "response": "Flu is a viral infection causing fever, cough, and fatigue. Tips: Rest, stay hydrated, consider antiviral medication, consult a doctor.",
                "response_hi": "फ्लू एक वायरल संक्रमण है जो बुखार, खांसी, थकान का कारण बनता है। टिप्स: आराम, हाइड्रेटेड रहें, एंटीवायरल दवा, डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Heart Disease Info",
                "content": "Heart disease affects the heart and blood vessels. Symptoms: chest pain, shortness of breath. Tips: Eat heart-healthy foods, exercise, manage stress, regular check-ups.",
                "language": "EN",
                "keywords": "heart disease,heart attack,cardiovascular",
                "keywords_hi": "हृदय रोग,हार्ट अटैक,हृदयवाहिका",
                "response": "Heart disease affects the heart and blood vessels. Symptoms: chest pain, shortness of breath. Tips: Eat heart-healthy foods, exercise, manage stress, regular check-ups.",
                "response_hi": "हृदय रोग हृदय और रक्त वाहिकाओं को प्रभावित करता है। लक्षण: छाती में दर्द, सांस की तकलीफ। टिप्स: हृदय-स्वस्थ भोजन, व्यायाम, तनाव प्रबंधन, नियमित जांच।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Cancer Info",
                "content": "Cancer involves abnormal cell growth. Symptoms: weight loss, persistent cough, lumps. Tips: Early detection is key, consult a doctor for screenings and treatment options.",
                "language": "EN",
                "keywords": "cancer,tumor,cancer symptoms",
                "keywords_hi": "कैंसर,ट्यूमर,कैंसर के लक्षण",
                "response": "Cancer involves abnormal cell growth. Symptoms: weight loss, persistent cough, lumps. Tips: Early detection is key, consult a doctor for screenings and treatment options.",
                "response_hi": "कैंसर में असामान्य कोशिका वृद्धि होती है। लक्षण: वजन कम होना, लगातार खांसी, गांठ। टिप्स: जल्दी पता लगाना महत्वपूर्ण, स्क्रीनिंग और उपचार के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Tuberculosis Info",
                "content": "Tuberculosis is a bacterial infection affecting the lungs. Symptoms: persistent cough, weight loss, fever. Tips: Seek medical treatment, complete antibiotic courses, avoid spreading.",
                "language": "EN",
                "keywords": "tuberculosis,tb,tb symptoms",
                "keywords_hi": "क्षय रोग,टीबी,टीबी के लक्षण",
                "response": "Tuberculosis is a bacterial infection affecting the lungs. Symptoms: persistent cough, weight loss, fever. Tips: Seek medical treatment, complete antibiotic courses, avoid spreading.",
                "response_hi": "क्षय रोग एक जीवाणु संक्रमण है जो फेफड़ों को प्रभावित करता है। लक्षण: लगातार खांसी, वजन कम होना, बुखार। टिप्स: चिकित्सा उपचार, एंटीबायोटिक कोर्स पूरा करें, फैलाव से बचें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Asthma Info",
                "content": "Asthma causes airway inflammation. Symptoms: wheezing, chest tightness, shortness of breath. Tips: Use inhalers, avoid triggers, consult a doctor for a management plan.",
                "language": "EN",
                "keywords": "asthma,wheezing,asthma symptoms",
                "keywords_hi": "दमा,घरघराहट,दमा के लक्षण",
                "response": "Asthma causes airway inflammation. Symptoms: wheezing, chest tightness, shortness of breath. Tips: Use inhalers, avoid triggers, consult a doctor for a management plan.",
                "response_hi": "दमा वायुमार्ग में सूजन का कारण बनता है। लक्षण: घरघराहट, छाती में जकड़न, सांस की तकलीफ। टिप्स: इनहेलर, ट्रिगर से बचें, प्रबंधन योजना के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Arthritis Info",
                "content": "Arthritis causes joint inflammation. Symptoms: joint pain, stiffness, swelling. Tips: Stay active, maintain a healthy weight, consult a doctor for medication or therapy.",
                "language": "EN",
                "keywords": "arthritis,joint pain,arthritis symptoms",
                "keywords_hi": "गठिया,जोड़ों का दर्द,गठिया के लक्षण",
                "response": "Arthritis causes joint inflammation. Symptoms: joint pain, stiffness, swelling. Tips: Stay active, maintain a healthy weight, consult a doctor for medication or therapy.",
                "response_hi": "गठिया जोड़ों में सूजन का कारण बनता है। लक्षण: जोड़ों में दर्द, अकड़न, सूजन। टिप्स: सक्रिय रहें, स्वस्थ वजन, दवा या थेरेपी के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Pneumonia Info",
                "content": "Pneumonia is a lung infection. Symptoms: cough, fever, chest pain. Tips: Seek medical care, rest, stay hydrated, complete prescribed antibiotics.",
                "language": "EN",
                "keywords": "pneumonia,lung infection,pneumonia symptoms",
                "keywords_hi": "निमोनिया,फेफड़े संक्रमण,निमोनिया के लक्षण",
                "response": "Pneumonia is a lung infection. Symptoms: cough, fever, chest pain. Tips: Seek medical care, rest, stay hydrated, complete prescribed antibiotics.",
                "response_hi": "निमोनिया फेफड़ों का संक्रमण है। लक्षण: खांसी, बुखार, छाती में दर्द। टिप्स: चिकित्सा देखभाल, आराम, हाइड्रेटेड रहें, निर्धारित एंटीबायोटिक्स पूरा करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Depression Info",
                "content": "Depression is a mental health condition. Symptoms: sadness, loss of interest, fatigue. Tips: Seek therapy, stay connected, consult a mental health professional.",
                "language": "EN",
                "keywords": "depression,sadness,depression symptoms",
                "keywords_hi": "अवसाद,उदासी,अवसाद के लक्षण",
                "response": "Depression is a mental health condition. Symptoms: sadness, loss of interest, fatigue. Tips: Seek therapy, stay connected, consult a mental health professional.",
                "response_hi": "अवसाद एक मानसिक स्वास्थ्य स्थिति है। लक्षण: उदासी, रुचि की कमी, थकान। टिप्स: थेरेपी लें, जुड़े रहें, मानसिक स्वास्थ्य विशेषज्ञ से परामर्श करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Common Cold Info",
                "content": "The common cold is a viral infection. Symptoms: runny nose, sore throat, cough. Tips: Rest, stay hydrated, use over-the-counter remedies, consult a doctor if severe.",
                "language": "EN",
                "keywords": "common cold,runny nose,cold symptoms",
                "keywords_hi": "सामान्य सर्दी,बहती नाक,सर्दी के लक्षण",
                "response": "The common cold is a viral infection. Symptoms: runny nose, sore throat, cough. Tips: Rest, stay hydrated, use over-the-counter remedies, consult a doctor if severe.",
                "response_hi": "सामान्य सर्दी एक वायरल संक्रमण है। लक्षण: बहती नाक, गले में खराश, खांसी। टिप्स: आराम, हाइड्रेटेड रहें, ओवर-द-काउंटर उपचार, गंभीर होने पर डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Hypertension Info",
                "content": "Hypertension is high blood pressure. Symptoms: headaches, dizziness, nosebleeds. Tips: Monitor BP, reduce salt, exercise, consult a doctor for medication.",
                "language": "EN",
                "keywords": "hypertension,high blood pressure,blood pressure",
                "keywords_hi": "उच्च रक्तचाप,हाई बीपी,रक्तचाप",
                "response": "Hypertension is high blood pressure. Symptoms: headaches, dizziness, nosebleeds. Tips: Monitor BP, reduce salt, exercise, consult a doctor for medication.",
                "response_hi": "उच्च रक्तचाप उच्च बीपी है। लक्षण: सिरदर्द, चक्कर, नकसीर। टिप्स: बीपी निगरानी, नमक कम करें, व्यायाम, दवा के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Anxiety Info",
                "content": "Anxiety is excessive worry. Symptoms: restlessness, rapid heartbeat, sweating. Tips: Practice mindfulness, deep breathing, consult a therapist for coping strategies.",
                "language": "EN",
                "keywords": "anxiety,restlessness,panic",
                "keywords_hi": "चिंता,घबराहट,पैनिक",
                "response": "Anxiety is excessive worry. Symptoms: restlessness, rapid heartbeat, sweating. Tips: Practice mindfulness, deep breathing, consult a therapist for coping strategies.",
                "response_hi": "चिंता अत्यधिक चिंता है। लक्षण: बेचैनी, तेज़ धड़कन, पसीना। टिप्स: माइंडफुलनेस, गहरी सांस, मुकाबला रणनीतियों के लिए थेरपिस्ट से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Obesity Info",
                "content": "Obesity is excessive body weight. Symptoms: high BMI, fatigue, joint pain. Tips: Balanced diet, regular exercise, consult a nutritionist or doctor.",
                "language": "EN",
                "keywords": "obesity,overweight,weight gain",
                "keywords_hi": "मोटापा,अधिक वजन,वजन बढ़ना",
                "response": "Obesity is excessive body weight. Symptoms: high BMI, fatigue, joint pain. Tips: Balanced diet, regular exercise, consult a nutritionist or doctor.",
                "response_hi": "मोटापा अत्यधिक शरीर का वजन है। लक्षण: उच्च बीएमआई, थकान, जोड़ों का दर्द। टिप्स: संतुलित आहार, नियमित व्यायाम, पोषण विशेषज्ञ या डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Insomnia Info",
                "content": "Insomnia is difficulty sleeping. Symptoms: trouble falling asleep, daytime fatigue. Tips: Maintain a sleep schedule, limit caffeine, consult a doctor for therapy or medication.",
                "language": "EN",
                "keywords": "insomnia,sleeplessness,trouble sleeping",
                "keywords_hi": "अनिद्रा,नींद न आना,सोने में परेशानी",
                "response": "Insomnia is difficulty sleeping. Symptoms: trouble falling asleep, daytime fatigue. Tips: Maintain a sleep schedule, limit caffeine, consult a doctor for therapy or medication.",
                "response_hi": "अनिद्रा नींद में कठिनाई है। लक्षण: सोने में कठिनाई, दिन में थकान। टिप्स: नींद का शेड्यूल, कैफीन सीमित करें, थेरेपी या दवा के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Meditation Info",
                "content": "Meditation promotes mental wellness. Benefits: reduces stress, improves focus. Tips: Practice 10-15 minutes daily, use guided apps, find a quiet space.",
                "language": "EN",
                "keywords": "meditation,mindfulness,calmness",
                "keywords_hi": "ध्यान,माइंडफुलनेस,शांति",
                "response": "Meditation promotes mental wellness. Benefits: reduces stress, improves focus. Tips: Practice 10-15 minutes daily, use guided apps, find a quiet space.",
                "response_hi": "ध्यान मानसिक कल्याण को बढ़ावा देता है। लाभ: तनाव कम, फोकस में सुधार। टिप्स: रोज़ 10-15 मिनट अभ्यास, गाइडेड ऐप्स, शांत स्थान।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Hydration Info",
                "content": "Hydration is essential for health. Benefits: improves energy, supports digestion. Tips: Drink 8-10 glasses of water daily, carry a water bottle, eat water-rich foods.",
                "language": "EN",
                "keywords": "hydration,water intake,stay hydrated",
                "keywords_hi": "हाइड्रेशन,पानी का सेवन,हाइड्रेटेड रहें",
                "response": "Hydration is essential for health. Benefits: improves energy, supports digestion. Tips: Drink 8-10 glasses of water daily, carry a water bottle, eat water-rich foods.",
                "response_hi": "हाइड्रेशन स्वास्थ्य के लिए आवश्यक है। लाभ: ऊर्जा में सुधार, पाचन समर्थन। टिप्स: रोज़ 8-10 गिलास पानी, पानी की बोतल, पानी युक्त खाद्य पदार्थ।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Nutrition Info",
                "content": "Good nutrition supports wellness. Benefits: boosts immunity, improves energy. Tips: Eat balanced meals, include fruits and vegetables, limit processed foods.",
                "language": "EN",
                "keywords": "nutrition,diet,healthy eating",
                "keywords_hi": "पोषण,आहार,स्वस्थ खाना",
                "response": "Good nutrition supports wellness. Benefits: boosts immunity, improves energy. Tips: Eat balanced meals, include fruits and vegetables, limit processed foods.",
                "response_hi": "अच्छा पोषण कल्याण का समर्थन करता है। लाभ: प्रतिरक्षा बढ़ाता है, ऊर्जा में सुधार। टिप्स: संतुलित भोजन, फल और सब्जियां, प्रोसेस्ड खाद्य पदार्थ सीमित करें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Exercise Info",
                "content": "Exercise improves physical and mental health. Benefits: boosts mood, increases energy. Tips: Aim for 30 minutes daily, mix cardio and strength, consult a trainer.",
                "language": "EN",
                "keywords": "exercise,workout,physical activity",
                "keywords_hi": "व्यायाम,वर्कआउट,शारीरिक गतिविधि",
                "response": "Exercise improves physical and mental health. Benefits: boosts mood, increases energy. Tips: Aim for 30 minutes daily, mix cardio and strength, consult a trainer.",
                "response_hi": "व्यायाम शारीरिक और मानसिक स्वास्थ्य को बेहतर बनाता है। लाभ: मूड बढ़ाता है, ऊर्जा बढ़ाता है। टिप्स: रोज़ 30 मिनट, कार्डियो और स्ट्रेंथ, ट्रेनर से परामर्श।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Stress Management Info",
                "content": "Stress management improves wellness. Benefits: better mood, improved sleep. Tips: Practice deep breathing, meditate, take breaks, seek support if needed.",
                "language": "EN",
                "keywords": "stress management,reduce stress,stay calm",
                "keywords_hi": "तनाव प्रबंधन,तनाव कम करें,शांत रहें",
                "response": "Stress management improves wellness. Benefits: better mood, improved sleep. Tips: Practice deep breathing, meditate, take breaks, seek support if needed.",
                "response_hi": "तनाव प्रबंधन कल्याण को बेहतर बनाता है। लाभ: बेहतर मूड, बेहतर नींद। टिप्स: गहरी सांस, ध्यान, ब्रेक लें, आवश्यकता हो तो समर्थन लें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Tips Info",
                "content": "Good sleep boosts health. Benefits: improves mood, enhances focus. Tips: Maintain a regular sleep schedule, avoid screens before bed, create a relaxing bedroom environment.",
                "language": "EN",
                "keywords": "sleep tips,better sleep,sleep improvement",
                "keywords_hi": "नींद के टिप्स,बेहतर नींद,नींद सुधारें",
                "response": "Good sleep boosts health. Benefits: improves mood, enhances focus. Tips: Maintain a regular sleep schedule, avoid screens before bed, create a relaxing bedroom environment.",
                "response_hi": "अच्छी नींद स्वास्थ्य को बढ़ावा देती है। लाभ: मूड में सुधार, फोकस बढ़ाता है। टिप्स: नियमित नींद शेड्यूल, सोने से पहले स्क्रीन से बचें, आरामदायक बेडरूम बनाएं।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Hygiene Info",
                "content": "Sleep hygiene improves rest quality. Benefits: enhances mood, boosts energy. Tips: Maintain a regular sleep schedule, limit screen time before bed, create a relaxing bedroom environment.",
                "language": "EN",
                "keywords": "sleep hygiene,healthy sleep habits,better sleep practices",
                "keywords_hi": "नींद स्वच्छता,स्वस्थ नींद की आदतें,बेहतर नींद अभ्यास",
                "response": "Sleep hygiene improves rest quality. Benefits: enhances mood, boosts energy. Tips: Maintain a regular sleep schedule, limit screen time before bed, create a relaxing bedroom environment.",
                "response_hi": "नींद स्वच्छता आराम की गुणवत्ता बढ़ाती है। लाभ: मूड में सुधार, ऊर्जा बढ़ती है। टिप्स: नियमित नींद शेड्यूल, सोने से पहले स्क्रीन टाइम सीमित करें, आरामदायक बेडरूम बनाएं।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Lucid Dreaming Info",
                "content": "Lucid dreaming lets you control your dreams. Benefits: enhances creativity, reduces nightmares. Tips: Practice reality checks, keep a dream journal, try mnemonic induction techniques.",
                "language": "EN",
                "keywords": "lucid dreaming,control dreams,dream awareness",
                "keywords_hi": "ल्यूसिड ड्रीमिंग,सपनों पर नियंत्रण,सपने की जागरूकता",
                "response": "Lucid dreaming lets you control your dreams. Benefits: enhances creativity, reduces nightmares. Tips: Practice reality checks, keep a dream journal, try mnemonic induction techniques.",
                "response_hi": "ल्यूसिड ड्रीमिंग आपको सपनों को नियंत्रित करने देता है। लाभ: रचनात्मकता बढ़ाता है, बुरे सपने कम करता है। टिप्स: रियलिटी चेक, ड्रीम जर्नल रखें, मेमोनिक इंडक्शन तकनीक आजमाएं।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Supplements Info",
                "content": "Sleep supplements may help with rest but consult a doctor first. Common options: melatonin, valerian root. Benefits: may improve sleep onset. Tips: Use as prescribed, avoid dependency, pair with good sleep hygiene.",
                "language": "EN",
                "keywords": "sleep supplements,melatonin,sleep aids",
                "keywords_hi": "नींद की गोलियां,मेलाटोनिन,नींद सहायता",
                "response": "Sleep supplements may help with rest but consult a doctor first. Common options: melatonin, valerian root. Benefits: may improve sleep onset. Tips: Use as prescribed, avoid dependency, pair with good sleep hygiene.",
                "response_hi": "नींद की गोलियां आराम में मदद कर सकती हैं, लेकिन पहले डॉक्टर से परामर्श करें। सामान्य विकल्प: मेलाटोनिन, वेलेरियन रूट। लाभ: नींद की शुरुआत में सुधार। टिप्स: निर्धारित उपयोग, निर्भरता से बचें, अच्छी नींद स्वच्छता के साथ जोड़ें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Circadian Rhythm Info",
                "content": "Your circadian rhythm regulates sleep and wakefulness. Benefits of alignment: better sleep, more energy, improved mood. Tips: Get morning sunlight, maintain a consistent sleep schedule, limit blue light at night.",
                "language": "EN",
                "keywords": "circadian rhythm,body clock,sleep cycle",
                "keywords_hi": "सर्कैडियन रिदम,शारीरिक घड़ी,नींद चक्र",
                "response": "Your circadian rhythm regulates sleep and wakefulness. Benefits of alignment: better sleep, more energy, improved mood. Tips: Get morning sunlight, maintain a consistent sleep schedule, limit blue light at night.",
                "response_hi": "आपका सर्कैडियन रिदम नींद और जागने को नियंत्रित करता है। संरेखण के लाभ: बेहतर नींद, अधिक ऊर्जा, बेहतर मूड। टिप्स: सुबह सूर्य प्रकाश लें, नियमित नींद शेड्यूल, रात में नीली रोशनी सीमित करें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Napping Benefits Info",
                "content": "Short naps (20-30 minutes) boost wellness. Benefits: improves alertness, enhances mood, reduces fatigue. Tips: Nap early afternoon, keep it short, avoid napping too late to protect nighttime sleep.",
                "language": "EN",
                "keywords": "napping,power nap,daytime sleep",
                "keywords_hi": "झपकी,पावर नैप,दिन में सोना",
                "response": "Short naps (20-30 minutes) boost wellness. Benefits: improves alertness, enhances mood, reduces fatigue. Tips: Nap early afternoon, keep it short, avoid napping too late to protect nighttime sleep.",
                "response_hi": "छोटी झपकियां (20-30 मिनट) कल्याण को बढ़ाती हैं। लाभ: सतर्कता, मूड में सुधार, थकान कम। टिप्स: दोपहर में जल्दी झपकी, छोटी रखें, रात की नींद के लिए देर से बचें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Environment Info",
                "content": "A good sleep environment promotes rest. Benefits: faster sleep onset, better sleep quality. Tips: Keep bedroom dark, quiet, and cool; use comfortable bedding; remove distractions.",
                "language": "EN",
                "keywords": "sleep environment,bedroom setup,sleep conditions",
                "keywords_hi": "नींद का माहौल,बेडरूम सेटअप,नींद की स्थिति",
                "response": "A good sleep environment promotes rest. Benefits: faster sleep onset, better sleep quality. Tips: Keep bedroom dark, quiet, and cool; use comfortable bedding; remove distractions.",
                "response_hi": "अच्छा नींद का माहौल आराम को बढ़ावा देता है। लाभ: जल्दी नींद, बेहतर नींद गुणवत्ता। टिप्स: बेडरूम को अंधेरा, शांत, और ठंडा रखें; आरामदायक बिस्तर; विचलन हटाएं।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Meditation Info",
                "content": "Sleep meditation calms the mind for better rest. Benefits: reduces stress, improves sleep onset. Tips: Practice guided meditation, focus on breathing, use calming audio before bed.",
                "language": "EN",
                "keywords": "sleep meditation,bedtime meditation,relaxation for sleep",
                "keywords_hi": "नींद ध्यान,सोने का ध्यान,नींद के लिए विश्राम",
                "response": "Sleep meditation calms the mind for better rest. Benefits: reduces stress, improves sleep onset. Tips: Practice guided meditation, focus on breathing, use calming audio before bed.",
                "response_hi": "नींद ध्यान मन को शांत कर बेहतर आराम देता है। लाभ: तनाव कम, नींद की शुरुआत में सुधार। टिप्स: गाइडेड ध्यान, सांस पर ध्यान, सोने से पहले शांत ऑडियो।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Nutrition Info",
                "content": "Nutrition impacts sleep quality. Benefits: better rest, improved mood. Tips: Avoid heavy meals at night, eat foods rich in magnesium or tryptophan, limit caffeine.",
                "language": "EN",
                "keywords": "sleep nutrition,food for sleep,diet for sleep",
                "keywords_hi": "नींद पोषण,नींद के लिए भोजन,नींद के लिए आहार",
                "response": "Nutrition impacts sleep quality. Benefits: better rest, improved mood. Tips: Avoid heavy meals at night, eat foods rich in magnesium or tryptophan, limit caffeine.",
                "response_hi": "पोषण नींद की गुणवत्ता को प्रभावित करता है। लाभ: बेहतर आराम, बेहतर मूड। टिप्स: रात में भारी भोजन से बचें, मैग्नीशियम या ट्रिप्टोफैन युक्त खाद्य, कैफीन सीमित करें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Stress Info",
                "content": "Managing stress improves sleep. Benefits: deeper sleep, less anxiety. Tips: Practice relaxation techniques, journal before bed, avoid stressful activities at night.",
                "language": "EN",
                "keywords": "sleep stress,stress and sleep,sleep anxiety",
                "keywords_hi": "नींद तनाव,तनाव और नींद,नींद चिंता",
                "response": "Managing stress improves sleep. Benefits: deeper sleep, less anxiety. Tips: Practice relaxation techniques, journal before bed, avoid stressful activities at night.",
                "response_hi": "तनाव प्रबंधन नींद को बेहतर बनाता है। लाभ: गहरी नींद, कम चिंता। टिप्स: विश्राम तकनीकें, सोने से पहले जर्नल, रात में तनावपूर्ण गतिविधियों से बचें।",
                "views": 0
            },
            {
                "category": "wellness",
                "title": "Sleep Tracking Info",
                "content": "Sleep tracking helps optimize rest. Benefits: identifies patterns, improves habits. Tips: Use wearables or apps like Fitbit, track sleep duration and quality, review weekly.",
                "language": "EN",
                "keywords": "sleep tracking,sleep monitor,sleep data",
                "keywords_hi": "नींद ट्रैकिंग,नींद मॉनिटर,नींद डेटा",
                "response": "Sleep tracking helps optimize rest. Benefits: identifies patterns, improves habits. Tips: Use wearables or apps like Fitbit, track sleep duration and quality, review weekly.",
                "response_hi": "नींद ट्रैकिंग आराम को अनुकूलित करती है। लाभ: पैटर्न की पहचान, आदतों में सुधार। टिप्स: फिटबिट जैसे वियरेबल्स या ऐप्स, नींद की अवधि और गुणवत्ता, साप्ताहिक समीक्षा।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Dengue Info",
                "content": "Dengue is a viral infection spread by mosquitoes. Symptoms: high fever, rash, joint pain, bleeding gums. Tips: Stay hydrated, rest, use paracetamol for fever, consult a doctor immediately.",
                "language": "EN",
                "keywords": "dengue,dengue fever,dengue symptoms",
                "keywords_hi": "डेंगू,डेंगू बुखार,डेंगू के लक्षण",
                "response": "Dengue is a viral infection spread by mosquitoes. Symptoms: high fever, rash, joint pain, bleeding gums. Tips: Stay hydrated, rest, use paracetamol for fever, consult a doctor immediately.",
                "response_hi": "डेंगू मच्छरों से फैलने वाला वायरल संक्रमण है। लक्षण: तेज बुखार, चकत्ते, जोड़ों का दर्द, मसूड़ों से खून। टिप्स: हाइड्रेटेड रहें, आराम करें, बुखार के लिए पैरासिटामोल, तुरंत डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Typhoid Info",
                "content": "Typhoid is a bacterial infection caused by Salmonella Typhi. Symptoms: high fever, abdominal pain, loss of appetite, confusion. Tips: Take prescribed antibiotics, stay hydrated, rest, consult a doctor.",
                "language": "EN",
                "keywords": "typhoid,typhoid fever,typhoid symptoms",
                "keywords_hi": "टायफायड,टायफायड बुखार,टायफायड के लक्षण",
                "response": "Typhoid is a bacterial infection caused by Salmonella Typhi. Symptoms: high fever, abdominal pain, loss of appetite, confusion. Tips: Take prescribed antibiotics, stay hydrated, rest, consult a doctor.",
                "response_hi": "टायफायड सैल्मोनेला टाइफी के कारण होने वाला जीवाणु संक्रमण है। लक्षण: तेज बुखार, पेट दर्द, भूख की कमी, भ्रम। टिप्स: निर्धारित एंटीबायोटिक्स, हाइड्रेटेड रहें, आराम, डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "COVID-19 Info",
                "content": "COVID-19 is a viral infection caused by SARS-CoV-2. Symptoms: fever, cough, shortness of breath, fatigue. Tips: Isolate, wear a mask, stay hydrated, consult a doctor for testing and treatment.",
                "language": "EN",
                "keywords": "covid-19,coronavirus,covid symptoms",
                "keywords_hi": "कोविड-19,कोरोनावायरस,कोविड के लक्षण",
                "response": "COVID-19 is a viral infection caused by SARS-CoV-2. Symptoms: fever, cough, shortness of breath, fatigue. Tips: Isolate, wear a mask, stay hydrated, consult a doctor for testing and treatment.",
                "response_hi": "कोविड-19 SARS-CoV-2 के कारण होने वाला वायरल संक्रमण है। लक्षण: बुखार, खांसी, सांस की तकलीफ, थकान। टिप्स: अलग रहें, मास्क पहनें, हाइड्रेटेड रहें, परीक्षण और उपचार के लिए डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Bronchitis Info",
                "content": "Bronchitis is inflammation of the bronchial tubes. Symptoms: persistent cough, wheezing, chest pain. Tips: Stay hydrated, use a humidifier, avoid irritants, consult a doctor for treatment.",
                "language": "EN",
                "keywords": "bronchitis,chronic cough,bronchitis symptoms",
                "keywords_hi": "ब्रोंकाइटिस,पुरानी खांसी,ब्रोंकाइटिस के लक्षण",
                "response": "Bronchitis is inflammation of the bronchial tubes. Symptoms: persistent cough, wheezing, chest pain. Tips: Stay hydrated, use a humidifier, avoid irritants, consult a doctor for treatment.",
                "response_hi": "ब्रोंकाइटिस ब्रोन्कियल ट्यूब की सूजन है। लक्षण: लगातार खांसी, घरघराहट, छाती में दर्द। टिप्स: हाइड्रेटेड रहें, ह्यूमिडिफायर, चिड़चिड़ाहट से बचें, उपचार के लिए डॉक्टर से परामर्श।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Meningitis Info",
                "content": "Meningitis is inflammation of the brain and spinal cord membranes. Symptoms: fever, severe headache, neck stiffness, confusion. Tips: Seek immediate medical attention, rest, follow prescribed treatment.",
                "language": "EN",
                "keywords": "meningitis,neck stiffness,meningitis symptoms",
                "keywords_hi": "मेनिन्जाइटिस,गर्दन में अकड़न,मेनिन्जाइटिस के लक्षण",
                "response": "Meningitis is inflammation of the brain and spinal cord membranes. Symptoms: fever, severe headache, neck stiffness, confusion. Tips: Seek immediate medical attention, rest, follow prescribed treatment.",
                "response_hi": "मेनिन्जाइटिस मस्तिष्क और रीढ़ की हड्डी की झिल्लियों की सूजन है। लक्षण: बुखार, गंभीर सिरदर्द, गर्दन में अकड़न, भ्रम। टिप्स: तत्काल चिकित्सा, आराम, निर्धारित उपचार का पालन करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Hepatitis Info",
                "content": "Hepatitis is inflammation of the liver. Symptoms: jaundice, fatigue, abdominal pain, nausea. Tips: Avoid alcohol, rest, stay hydrated, consult a doctor for antiviral treatment.",
                "language": "EN",
                "keywords": "hepatitis,liver infection,hepatitis symptoms",
                "keywords_hi": "हैपेटाइटिस,लीवर संक्रमण,हैपेटाइटिस के लक्षण",
                "response": "Hepatitis is inflammation of the liver. Symptoms: jaundice, fatigue, abdominal pain, nausea. Tips: Avoid alcohol, rest, stay hydrated, consult a doctor for antiviral treatment.",
                "response_hi": "हैपेटाइटिस लीवर की सूजन है। लक्षण: पीलिया, थकान, पेट दर्द, मतली। टिप्स: शराब से बचें, आराम, हाइड्रेटेड रहें, एंटीवायरल उपचार के लिए डॉक्टर से परामर्श करें।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "HIV Info",
                "content": "HIV is a virus that attacks the immune system. Symptoms: fever, weight loss, fatigue. Tips: Seek medical advice, start antiretroviral therapy, maintain a healthy lifestyle.",
                "language": "EN",
                "keywords": "hiv,aids,hiv symptoms",
                "keywords_hi": "एचआईवी,एड्स,एचआईवी के लक्षण",
                "response": "HIV is a virus that attacks the immune system. Symptoms: fever, weight loss, fatigue. Tips: Seek medical advice, start antiretroviral therapy, maintain a healthy lifestyle.",
                "response_hi": "एचआईवी एक वायरस है जो प्रतिरक्षा प्रणाली पर हमला करता है। लक्षण: बुखार, वजन कम होना, थकान। टिप्स: चिकित्सा सलाह, एंटीरेट्रोवायरल थेरेपी शुरू करें, स्वस्थ जीवनशैली।",
                "views": 0
            },
            {
                "category": "disease",
                "title": "Irritable Bowel Syndrome Info",
                "content": "Irritable Bowel Syndrome (IBS) affects the digestive system. Symptoms: bloating, abdominal pain, diarrhea. Tips: Manage diet, reduce stress, consult a doctor for medication.",
                "language": "EN",
                "keywords": "irritable bowel syndrome,ibs,ibs symptoms",
                "keywords_hi": "इरिटेबल बाउल सिंड्रोम,आईबीएस,आईबीएस के लक्षण",
                "response": "Irritable Bowel Syndrome (IBS) affects the digestive system. Symptoms: bloating, abdominal pain, diarrhea. Tips: Manage diet, reduce stress, consult a doctor for medication.",
                "response_hi": "इरिटेबल बाउल सिंड्रोम (आईबीएस) पाचन तंत्र को प्रभावित करता है। लक्षण: पेट फूलना, पेट दर्द, दस्त। टिप्स: आहार प्रबंधन, तनाव कम करें, दवा के लिए डॉक्टर से परामर्श।",
                "views": 0
            }
        ]
        
        if knowledge_data:
            for item in knowledge_data:
                c.execute("SELECT id FROM knowledge_base WHERE title = ?", (item['title'],))
                if c.fetchone() is None:
                    c.execute('''
                        INSERT INTO knowledge_base (category, title, content, language, keywords, keywords_hi, response, response_hi, views)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (item.get('category'), item.get('title'), item.get('content'), item.get('language'), item.get('keywords'), item.get('keywords_hi'), item.get('response'), item.get('response_hi'), item.get('views', 0)))
        c.execute("SELECT id FROM users WHERE email='user1@example.com'")
        user1_id_result = c.fetchone()
        if user1_id_result:
            user1_id = user1_id_result[0]
            c.execute("INSERT OR IGNORE INTO wellness_logs (user_id, mood, sleep_quality, stress_level, log_date) VALUES (?, ?, ?, ?, ?)",
                      (user1_id, '🙂 Good', '😴 Excellent', '😌 Low', '2025-10-13 08:00:00'))
            c.execute("INSERT OR IGNORE INTO user_goals (user_id, description, status, created_at) VALUES (?, ?, ?, ?)",
                      (user1_id, 'Walk for 30 minutes every day this week.', 'active', '2025-10-12 09:00:00'))

        conn.commit()
        print("Database seeded successfully!")
    except Exception as e:
        print(f"An error occurred during database seeding: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    seed_database()
