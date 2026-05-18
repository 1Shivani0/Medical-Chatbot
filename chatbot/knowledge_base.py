"""
Medical Knowledge Base
Contains symptom-disease mappings, health tips, and medical FAQs.
Data is for educational purposes only.
"""

# ── Symptom → Disease Mapping ──────────────────────────────────────────────────
SYMPTOM_DISEASE_MAP = {
    "fever": {
        "possible_conditions": ["Common Cold", "Influenza (Flu)", "COVID-19", "Malaria", "Typhoid", "Dengue Fever"],
        "description": "Fever is a temporary rise in body temperature, often due to an infection.",
        "severity": "moderate",
        "advice": "Stay hydrated, rest, and monitor temperature. Seek medical attention if fever exceeds 103°F (39.4°C) or persists beyond 3 days.",
        "home_remedies": ["Drink plenty of fluids", "Rest adequately", "Use a cool compress", "Take OTC fever reducers as directed"]
    },
    "headache": {
        "possible_conditions": ["Tension Headache", "Migraine", "Sinusitis", "Hypertension", "Dehydration", "Cluster Headache"],
        "description": "Headaches can range from mild discomfort to severe, debilitating pain.",
        "severity": "mild",
        "advice": "Rest in a quiet, dark room. Stay hydrated. Seek immediate care if headache is sudden and severe ('thunderclap'), or accompanied by stiff neck, confusion, or vision changes.",
        "home_remedies": ["Rest in a dark, quiet room", "Apply cold or warm compress", "Stay hydrated", "Practice relaxation techniques"]
    },
    "cough": {
        "possible_conditions": ["Common Cold", "Bronchitis", "Asthma", "COVID-19", "Pneumonia", "GERD", "Allergies"],
        "description": "A cough is a reflex action to clear the airways of mucus, irritants, or foreign particles.",
        "severity": "mild",
        "advice": "Monitor duration and type. Seek care if cough produces blood, lasts more than 3 weeks, or is accompanied by shortness of breath.",
        "home_remedies": ["Honey and warm water", "Steam inhalation", "Stay hydrated", "Elevate head while sleeping"]
    },
    "chest pain": {
        "possible_conditions": ["Angina", "Heart Attack", "Costochondritis", "GERD", "Pulmonary Embolism", "Anxiety"],
        "description": "Chest pain can originate from the heart, lungs, esophagus, muscles, or ribs.",
        "severity": "high",
        "advice": "⚠️ SEEK EMERGENCY CARE IMMEDIATELY if chest pain is severe, crushing, or radiates to the arm/jaw. Do not ignore chest pain.",
        "home_remedies": ["Call emergency services immediately for severe pain", "Sit or lie down", "Loosen tight clothing"]
    },
    "shortness of breath": {
        "possible_conditions": ["Asthma", "COPD", "Heart Failure", "Pneumonia", "Anemia", "Anxiety", "COVID-19"],
        "description": "Difficulty breathing or feeling unable to get enough air.",
        "severity": "high",
        "advice": "⚠️ Seek immediate medical attention if sudden or severe. Sit upright and try to stay calm while awaiting help.",
        "home_remedies": ["Sit upright", "Pursed-lip breathing", "Use prescribed inhaler if available"]
    },
    "nausea": {
        "possible_conditions": ["Gastroenteritis", "Food Poisoning", "Motion Sickness", "Pregnancy", "Migraine", "Appendicitis"],
        "description": "An unpleasant sensation in the stomach that may precede vomiting.",
        "severity": "mild",
        "advice": "Eat bland foods, stay hydrated with small sips. Seek care if accompanied by severe abdominal pain or signs of dehydration.",
        "home_remedies": ["Ginger tea", "Small, bland meals (BRAT diet)", "Stay hydrated", "Avoid strong odors"]
    },
    "vomiting": {
        "possible_conditions": ["Gastroenteritis", "Food Poisoning", "Appendicitis", "Migraine", "Concussion"],
        "description": "Forceful expulsion of stomach contents through the mouth.",
        "severity": "moderate",
        "advice": "Prevent dehydration by sipping clear fluids. Seek care if vomiting blood, lasts more than 24 hours, or is accompanied by severe abdominal pain.",
        "home_remedies": ["Sip clear fluids slowly", "Avoid solid food temporarily", "Ginger or peppermint tea", "Rest"]
    },
    "diarrhea": {
        "possible_conditions": ["Gastroenteritis", "Food Poisoning", "IBS", "Crohn's Disease", "Celiac Disease", "Infection"],
        "description": "Loose, watery stools occurring more frequently than usual.",
        "severity": "mild",
        "advice": "Stay hydrated with oral rehydration solutions. Seek care if bloody, lasts more than 2 days, or accompanied by high fever.",
        "home_remedies": ["Oral rehydration solution (ORS)", "BRAT diet", "Avoid dairy and fatty foods", "Probiotics"]
    },
    "fatigue": {
        "possible_conditions": ["Anemia", "Hypothyroidism", "Diabetes", "Depression", "Sleep Apnea", "Chronic Fatigue Syndrome"],
        "description": "Persistent tiredness or exhaustion not relieved by rest.",
        "severity": "mild",
        "advice": "Maintain regular sleep schedule, balanced diet, and exercise. Consult a doctor if fatigue is persistent and unexplained.",
        "home_remedies": ["Maintain consistent sleep schedule", "Regular light exercise", "Balanced nutrition", "Limit caffeine and alcohol"]
    },
    "sore throat": {
        "possible_conditions": ["Strep Throat", "Common Cold", "Tonsillitis", "Mononucleosis", "GERD", "Allergies"],
        "description": "Pain, scratchiness, or irritation of the throat.",
        "severity": "mild",
        "advice": "Gargle with warm salt water. Seek care if throat is severely swollen, you have difficulty swallowing, or symptoms persist beyond a week.",
        "home_remedies": ["Warm salt water gargle", "Honey and lemon tea", "Throat lozenges", "Stay hydrated"]
    },
    "back pain": {
        "possible_conditions": ["Muscle Strain", "Herniated Disc", "Sciatica", "Kidney Stones", "Osteoporosis", "Spondylitis"],
        "description": "Pain in the lower, middle, or upper back.",
        "severity": "moderate",
        "advice": "Apply ice/heat, rest, and gentle stretching. Seek care if pain radiates down the leg, is accompanied by numbness, or follows an injury.",
        "home_remedies": ["Ice pack for first 48 hours, then heat", "Gentle stretching", "Over-the-counter pain relievers", "Maintain good posture"]
    },
    "abdominal pain": {
        "possible_conditions": ["Appendicitis", "Gastritis", "IBS", "Kidney Stones", "Gallstones", "Peptic Ulcer"],
        "description": "Pain or discomfort in the area between the chest and groin.",
        "severity": "moderate",
        "advice": "⚠️ Seek immediate care if pain is severe, sudden, or in the lower right abdomen (possible appendicitis). Do not eat or drink if appendicitis is suspected.",
        "home_remedies": ["Heating pad for cramps", "Peppermint tea for gas", "Avoid spicy/fatty foods", "Stay hydrated"]
    },
    "dizziness": {
        "possible_conditions": ["Vertigo", "Low Blood Pressure", "Anemia", "Dehydration", "Inner Ear Infection", "Stroke"],
        "description": "A sensation of spinning, lightheadedness, or unsteadiness.",
        "severity": "moderate",
        "advice": "Sit or lie down immediately to prevent falls. Seek emergency care if dizziness is sudden and severe, especially with headache, vision changes, or difficulty speaking.",
        "home_remedies": ["Sit or lie down immediately", "Stay hydrated", "Avoid sudden position changes", "Ginger tea"]
    },
    "rash": {
        "possible_conditions": ["Allergic Reaction", "Eczema", "Psoriasis", "Contact Dermatitis", "Chickenpox", "Measles"],
        "description": "A change in skin color, texture, or appearance.",
        "severity": "mild",
        "advice": "Avoid scratching. Seek immediate care if rash spreads rapidly, is accompanied by difficulty breathing, or follows a new medication.",
        "home_remedies": ["Cool compress", "Calamine lotion", "Avoid known irritants", "Keep skin moisturized"]
    },
    "joint pain": {
        "possible_conditions": ["Arthritis", "Gout", "Lupus", "Bursitis", "Tendinitis", "Lyme Disease"],
        "description": "Discomfort, aches, or soreness in any of the body's joints.",
        "severity": "moderate",
        "advice": "Rest the affected joint, apply ice/heat. Seek care if joint is swollen, red, warm, or if pain is severe and persistent.",
        "home_remedies": ["RICE method (Rest, Ice, Compression, Elevation)", "Gentle range-of-motion exercises", "Anti-inflammatory diet", "Warm Epsom salt soak"]
    },
    "insomnia": {
        "possible_conditions": ["Anxiety", "Depression", "Sleep Apnea", "Restless Leg Syndrome", "Hyperthyroidism", "Chronic Pain"],
        "description": "Difficulty falling asleep, staying asleep, or getting restful sleep.",
        "severity": "mild",
        "advice": "Practice good sleep hygiene. Consult a doctor if insomnia persists more than a month or significantly impacts daily functioning.",
        "home_remedies": ["Consistent sleep schedule", "Limit screen time before bed", "Relaxation techniques", "Avoid caffeine after noon"]
    },
    "high blood pressure": {
        "possible_conditions": ["Essential Hypertension", "Kidney Disease", "Thyroid Disorder", "Sleep Apnea", "Adrenal Gland Tumor"],
        "description": "Blood pressure consistently above 130/80 mmHg.",
        "severity": "high",
        "advice": "Monitor regularly. Seek immediate care if BP exceeds 180/120 mmHg (hypertensive crisis) with symptoms like chest pain or severe headache.",
        "home_remedies": ["Reduce sodium intake", "Regular aerobic exercise", "DASH diet", "Limit alcohol", "Stress management"]
    },
    "diabetes symptoms": {
        "possible_conditions": ["Type 1 Diabetes", "Type 2 Diabetes", "Prediabetes", "Gestational Diabetes"],
        "description": "Common symptoms include excessive thirst, frequent urination, fatigue, and blurred vision.",
        "severity": "high",
        "advice": "Consult a doctor for blood glucose testing. Diabetes requires professional diagnosis and management.",
        "home_remedies": ["Monitor blood sugar", "Low-glycemic diet", "Regular exercise", "Stay hydrated"]
    }
}

# ── First Aid Information ──────────────────────────────────────────────────────
FIRST_AID = {
    "heart attack": {
        "steps": [
            "Call emergency services (911) immediately",
            "Have the person sit or lie down in a comfortable position",
            "Loosen any tight clothing",
            "If prescribed, help them take nitroglycerin",
            "If unconscious and not breathing, begin CPR",
            "Use an AED if available"
        ],
        "warning": "Do NOT leave the person alone. Do NOT give food or water."
    },
    "choking": {
        "steps": [
            "Ask 'Are you choking?' — if they can speak, encourage coughing",
            "If unable to speak/breathe, perform the Heimlich maneuver",
            "Stand behind the person, wrap arms around their waist",
            "Make a fist above the navel, thrust inward and upward",
            "Repeat until object is expelled or person loses consciousness",
            "Call 911 if unsuccessful"
        ],
        "warning": "For infants under 1 year, use back blows and chest thrusts instead."
    },
    "burns": {
        "steps": [
            "Remove from heat source immediately",
            "Cool the burn under cool (not cold) running water for 10-20 minutes",
            "Do NOT use ice, butter, or toothpaste",
            "Cover loosely with a sterile bandage",
            "Take OTC pain reliever if needed",
            "Seek medical care for burns larger than 3 inches or on face/hands/genitals"
        ],
        "warning": "Do NOT break blisters. Seek emergency care for severe burns."
    },
    "bleeding": {
        "steps": [
            "Apply direct pressure with a clean cloth or bandage",
            "Maintain pressure for at least 15 minutes without lifting",
            "Elevate the injured area above heart level if possible",
            "If blood soaks through, add more material without removing the first",
            "Seek emergency care if bleeding is severe or doesn't stop"
        ],
        "warning": "Do NOT remove embedded objects. Call 911 for severe bleeding."
    },
    "fracture": {
        "steps": [
            "Immobilize the injured area — do not try to straighten it",
            "Apply ice wrapped in cloth to reduce swelling",
            "Elevate if possible",
            "Seek immediate medical attention",
            "For open fractures (bone visible), cover with clean cloth and call 911"
        ],
        "warning": "Do NOT move the person if spinal injury is suspected."
    },
    "seizure": {
        "steps": [
            "Stay calm and time the seizure",
            "Clear the area of hard or sharp objects",
            "Gently turn the person on their side (recovery position)",
            "Do NOT restrain or put anything in their mouth",
            "Stay with them until fully conscious",
            "Call 911 if seizure lasts more than 5 minutes or person doesn't regain consciousness"
        ],
        "warning": "Never put fingers or objects in the mouth of a person having a seizure."
    },
    "stroke": {
        "steps": [
            "Use the FAST test: Face drooping, Arm weakness, Speech difficulty, Time to call 911",
            "Call emergency services immediately",
            "Note the time symptoms started",
            "Keep the person calm and still",
            "Do NOT give food, water, or medication",
            "Perform CPR if unconscious and not breathing"
        ],
        "warning": "Time is critical. Every minute counts in stroke treatment."
    }
}

# ── Health Tips ────────────────────────────────────────────────────────────────
HEALTH_TIPS = [
    "💧 Drink at least 8 glasses (2 liters) of water daily to stay properly hydrated.",
    "🏃 Aim for at least 150 minutes of moderate aerobic activity per week.",
    "🥗 Eat a balanced diet rich in fruits, vegetables, whole grains, and lean proteins.",
    "😴 Adults need 7-9 hours of quality sleep per night for optimal health.",
    "🧘 Practice stress management through meditation, yoga, or deep breathing exercises.",
    "🚭 Avoid smoking and limit alcohol consumption to reduce chronic disease risk.",
    "🩺 Schedule regular health check-ups and screenings even when feeling well.",
    "🧴 Wash hands frequently for at least 20 seconds to prevent infection spread.",
    "☀️ Apply SPF 30+ sunscreen daily to protect against UV radiation.",
    "🦷 Brush teeth twice daily and floss once daily for good oral health.",
    "📱 Limit screen time and take regular breaks to reduce eye strain.",
    "🤝 Maintain social connections — strong relationships support mental health.",
    "🧠 Keep your mind active with reading, puzzles, and learning new skills.",
    "🌿 Spend time in nature — even 20 minutes outdoors can reduce stress hormones.",
    "💊 Never self-medicate with prescription drugs or share medications."
]

# ── Medical FAQs ───────────────────────────────────────────────────────────────
MEDICAL_FAQS = {
    "bmi": "BMI (Body Mass Index) is calculated as weight(kg) / height(m)². Ranges: Underweight < 18.5 | Normal: 18.5–24.9 | Overweight: 25–29.9 | Obese: ≥ 30.",
    "blood pressure": "Normal blood pressure is below 120/80 mmHg. Elevated: 120-129/<80. Stage 1 Hypertension: 130-139/80-89. Stage 2: ≥140/≥90.",
    "blood sugar": "Fasting blood sugar: Normal < 100 mg/dL | Prediabetes: 100-125 mg/dL | Diabetes: ≥ 126 mg/dL. Post-meal (2hr): Normal < 140 mg/dL.",
    "heart rate": "Normal resting heart rate for adults: 60-100 beats per minute. Athletes may have rates as low as 40 bpm.",
    "temperature": "Normal body temperature: 97°F–99°F (36.1°C–37.2°C). Fever is generally defined as ≥ 100.4°F (38°C).",
    "oxygen saturation": "Normal SpO2 (blood oxygen saturation): 95-100%. Below 90% is considered low and requires medical attention.",
    "cholesterol": "Desirable total cholesterol: < 200 mg/dL. LDL ('bad'): < 100 mg/dL optimal. HDL ('good'): ≥ 60 mg/dL is protective.",
    "calories": "Average daily caloric needs: Women: 1,600-2,400 kcal | Men: 2,000-3,000 kcal. Varies by age, activity level, and health goals.",
    "vaccination": "Key adult vaccines include: Flu (annual), Tdap (every 10 years), COVID-19, Shingles (50+), Pneumococcal (65+). Consult your doctor for a personalized schedule.",
    "sleep": "Adults need 7-9 hours of sleep. Teens need 8-10 hours. Children 6-12 need 9-12 hours. Consistent sleep schedules improve sleep quality."
}

# ── Emergency Contacts ─────────────────────────────────────────────────────────
EMERGENCY_CONTACTS = {
    "Emergency Services": "911 (US) | 112 (EU) | 999 (UK)",
    "Poison Control": "1-800-222-1222 (US)",
    "Suicide & Crisis Lifeline": "988 (US) | Call or Text",
    "Mental Health Crisis": "Text HOME to 741741 (Crisis Text Line)",
    "Non-Emergency Medical": "Consult your primary care physician"
}

# ── Greetings & Intents ────────────────────────────────────────────────────────
GREETINGS = [
    "hello", "hi", "hey", "good morning", "good afternoon", "good evening",
    "howdy", "greetings", "hii", "helo", "heyy", "sup", "what's up", "whats up",
    "namaste", "hola", "yo", "good day"
]
FAREWELLS = [
    "bye", "goodbye", "see you", "take care", "farewell", "exit", "quit",
    "byee", "good night", "goodnight", "see ya", "later", "tata", "cya"
]
THANKS = [
    "thank you", "thanks", "thank u", "thx", "appreciate it", "helpful",
    "thankyou", "ty", "thnx", "thnks", "great help", "very helpful", "nice", "awesome"
]
HELP_KEYWORDS = [
    "help", "what can you do", "features", "commands", "options",
    "how does this work", "what do you know", "guide me", "show me what you can do",
    "i dont know what to ask", "i don't know what to ask"
]
EMERGENCY_KEYWORDS = [
    "emergency", "urgent", "critical", "dying", "can't breathe", "cannot breathe",
    "cant breathe", "unconscious", "severe pain", "heart attack", "stroke", "overdose",
    "not breathing", "stopped breathing", "fainted", "collapsed", "unresponsive",
    "bleeding heavily", "blood everywhere", "poisoned", "suicide", "kill myself"
]

# ── Natural Language Symptom Aliases ──────────────────────────────────────────
# Maps casual / broken English phrases → canonical symptom key in SYMPTOM_DISEASE_MAP
SYMPTOM_ALIASES = {
    # Fever
    "fever": [
        "high temperature", "high temp", "body is hot", "body hot", "feeling hot",
        "temperature is high", "running a fever", "got fever", "have fever",
        "my body is burning", "burning up", "feel feverish", "feverish",
        "temp is high", "body temperature high", "i am hot", "feeling warm"
    ],
    # Headache
    "headache": [
        "head hurts", "head is hurting", "head pain", "my head hurts",
        "head ache", "head is paining", "pain in head", "head is heavy",
        "head feels heavy", "throbbing head", "head is throbbing",
        "migraine", "head spinning", "head is spinning", "skull hurts",
        "pain in my head", "head is killing me", "terrible headache"
    ],
    # Cough
    "cough": [
        "coughing", "coughing a lot", "dry cough", "wet cough", "bad cough",
        "cant stop coughing", "can't stop coughing", "keep coughing",
        "cough a lot", "throat cough", "coughing up", "coughing badly",
        "cough since", "cough for days"
    ],
    # Chest pain
    "chest pain": [
        "chest hurts", "chest is hurting", "pain in chest", "chest ache",
        "chest is paining", "heart hurts", "heart is hurting", "chest tightness",
        "tight chest", "chest feels tight", "pressure in chest", "chest pressure",
        "chest discomfort", "pain in my chest", "chest is heavy"
    ],
    # Shortness of breath
    "shortness of breath": [
        "hard to breathe", "difficulty breathing", "trouble breathing",
        "breathing problem", "breathing difficulty", "breathless",
        "out of breath", "short of breath", "cant breathe properly",
        "can't breathe properly", "breathing is hard", "breathing fast",
        "breathing trouble", "not able to breathe", "unable to breathe"
    ],
    # Nausea
    "nausea": [
        "feel like vomiting", "feel like throwing up", "want to vomit",
        "nauseous", "feeling nauseous", "stomach feels sick", "sick feeling",
        "queasy", "feel queasy", "uneasy stomach", "stomach upset",
        "feel sick", "feeling sick", "want to throw up", "urge to vomit"
    ],
    # Vomiting
    "vomiting": [
        "throwing up", "threw up", "vomited", "puking", "puke",
        "keep vomiting", "cant stop vomiting", "vomit a lot",
        "been vomiting", "vomiting since", "vomited many times"
    ],
    # Diarrhea
    "diarrhea": [
        "loose motion", "loose motions", "loose stool", "watery stool",
        "stomach running", "running stomach", "frequent toilet", "going to toilet a lot",
        "stomach upset", "upset stomach", "loose potty", "watery poop",
        "diarrhoea", "diarhea", "diarea", "loose bowel"
    ],
    # Fatigue
    "fatigue": [
        "tired", "very tired", "always tired", "feeling tired", "exhausted",
        "no energy", "low energy", "feel weak", "feeling weak", "weakness",
        "body weakness", "body feels weak", "lethargic", "feeling lazy",
        "no strength", "cant do anything", "drained", "worn out",
        "sleepy all the time", "always sleepy", "feel drained"
    ],
    # Sore throat
    "sore throat": [
        "throat pain", "throat hurts", "throat is hurting", "throat ache",
        "throat is sore", "pain in throat", "throat is paining",
        "throat irritation", "scratchy throat", "throat burning",
        "throat feels bad", "difficulty swallowing", "hard to swallow",
        "cant swallow", "swallowing pain"
    ],
    # Back pain
    "back pain": [
        "back hurts", "back is hurting", "pain in back", "back ache",
        "backache", "lower back pain", "upper back pain", "back is paining",
        "spine pain", "back is killing me", "back problem", "back issue",
        "waist pain", "waist hurts", "pain in waist"
    ],
    # Abdominal pain
    "abdominal pain": [
        "stomach pain", "stomach hurts", "stomach ache", "stomachache",
        "tummy pain", "tummy ache", "belly pain", "belly hurts",
        "stomach is paining", "pain in stomach", "abdomen pain",
        "stomach cramps", "cramps in stomach", "stomach is hurting",
        "gut pain", "pain in belly", "stomach is killing me"
    ],
    # Dizziness
    "dizziness": [
        "dizzy", "feeling dizzy", "feel dizzy", "head is spinning",
        "room is spinning", "spinning feeling", "lightheaded", "light headed",
        "feel lightheaded", "unsteady", "losing balance", "balance problem",
        "vertigo", "giddy", "feeling giddy", "head feels light"
    ],
    # Rash
    "rash": [
        "skin rash", "rashes", "red spots", "itchy skin", "skin itching",
        "skin is itching", "itching all over", "red patches", "skin bumps",
        "hives", "skin allergy", "allergic rash", "skin irritation",
        "spots on skin", "skin is red", "redness on skin"
    ],
    # Joint pain
    "joint pain": [
        "joint hurts", "joints hurt", "joint ache", "knee pain", "knee hurts",
        "elbow pain", "shoulder pain", "hip pain", "ankle pain", "wrist pain",
        "joints are paining", "pain in joints", "stiff joints", "joint stiffness",
        "arthritis pain", "body ache", "body is aching", "all body pain"
    ],
    # Insomnia
    "insomnia": [
        "cant sleep", "can't sleep", "cannot sleep", "not able to sleep", "unable to sleep",
        "sleep problem", "sleeping problem", "no sleep", "trouble sleeping",
        "difficulty sleeping", "sleep disorder", "wake up at night",
        "waking up at night", "sleep is disturbed", "disturbed sleep",
        "lying awake", "cannot fall asleep", "sleep issues",
        "cant sleep at night", "cannot sleep at night", "not sleeping well",
        "sleep is bad", "bad sleep", "no proper sleep"
    ],
    # High blood pressure
    "high blood pressure": [
        "bp is high", "blood pressure high", "high bp", "hypertension",
        "bp problem", "blood pressure problem", "bp is elevated",
        "pressure is high", "bp high", "my bp is high"
    ],
    # Diabetes symptoms
    "diabetes symptoms": [
        "sugar is high", "blood sugar high", "high sugar", "diabetes",
        "diabetic symptoms", "sugar problem", "sugar level high",
        "frequent urination", "urinating a lot", "thirsty all the time",
        "always thirsty", "excessive thirst", "blurry vision", "blurred vision"
    ]
}

# ── Symptom Autocomplete Suggestions ──────────────────────────────────────────
# Shown as live hints while user types
AUTOCOMPLETE_HINTS = [
    "I have a fever",
    "I have a headache",
    "I have a cough",
    "I have chest pain",
    "I feel dizzy",
    "I have back pain",
    "I have stomach pain",
    "I feel tired and weak",
    "I have a sore throat",
    "I have a rash",
    "I can't sleep",
    "I feel nauseous",
    "I have joint pain",
    "I have shortness of breath",
    "My head hurts badly",
    "My stomach is upset",
    "I keep vomiting",
    "I have loose motions",
    "I feel very weak",
    "I have high blood pressure",
    "First aid for burns",
    "First aid for choking",
    "First aid for bleeding",
    "First aid for fracture",
    "What is normal blood pressure?",
    "What is normal blood sugar?",
    "What is BMI?",
    "Give me a health tip",
    "How much water should I drink?",
    "How many hours of sleep do I need?",
]
