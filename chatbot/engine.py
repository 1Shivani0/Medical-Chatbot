"""
MediBot Engine v3 — Smart NLP Medical Chatbot
Understands free-text, typos, broken English, casual phrases.
"""

import re
import random
from typing import Dict, List, Any, Optional

from chatbot.nlp import normalise, extract_symptoms_from_freetext, extract_duration, extract_severity_words
from chatbot.knowledge_base import (
    SYMPTOM_DISEASE_MAP, SYMPTOM_ALIASES, FIRST_AID,
    HEALTH_TIPS, MEDICAL_FAQS, EMERGENCY_CONTACTS,
    GREETINGS, FAREWELLS, THANKS, HELP_KEYWORDS, EMERGENCY_KEYWORDS,
)


class MedicalChatEngine:
    def __init__(self):
        self.sessions: Dict[str, Dict] = {}

    # ── Public ─────────────────────────────────────────────────────────────────
    def process(self, message: str, session_id: str) -> Dict[str, Any]:
        raw = message.strip()
        norm = normalise(raw)

        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "symptoms": [], "message_count": 0,
                "last_topic": None, "awaiting_end": False
            }
        ctx = self.sessions[session_id]
        ctx["message_count"] += 1

        # ── End-chat confirm ───────────────────────────────────────────────────
        if ctx["awaiting_end"]:
            ctx["awaiting_end"] = False
            if any(w in norm for w in ["yes","end","done","finish","stop","exit","quit","bye","goodbye","no more","ok","okay","sure"]):
                return self._end_chat()
            return {"response": "Great! 😊 I'm still here. What else can I help you with?",
                    "type": "continue",
                    "suggestions": ["I have a symptom","Give me a health tip","First aid guide"]}

        # ── Priority pipeline ──────────────────────────────────────────────────
        if self._is_emergency(norm):
            return self._emergency()

        if self._matches(norm, GREETINGS):
            return self._greeting()

        if self._matches(norm, FAREWELLS):
            ctx["awaiting_end"] = True
            return self._farewell_confirm()

        if self._matches(norm, THANKS) and not any(
            w in norm for w in ["pain","hurt","ache","fever","cough","anxiety","stress","depress"]):
            return self._thanks()

        if self._matches(norm, HELP_KEYWORDS):
            return self._help()

        if any(p in norm for p in ["end chat","end session","close chat","stop chat",
                                    "i am done","that is all","thats all","nothing else",
                                    "yes end","yes end chat"]):
            ctx["awaiting_end"] = True
            return self._ask_end_or_continue()

        if any(p in norm for p in ["when should i see","should i see a doctor",
                                    "do i need a doctor","should i go to hospital",
                                    "is it serious","is this serious","is it dangerous",
                                    "need doctor","see doctor"]):
            return self._see_doctor(ctx)

        # ── Conversational follow-ups (must be before symptom detection) ───────
        # "I have other symptoms too" / "I have more symptoms"
        if any(p in norm for p in ["other symptom","more symptom","another symptom",
                                    "also have","i also","have more symptom","something else",
                                    "other problem","more problem","additional symptom"]):
            return self._ask_more_symptoms(ctx)

        # "What can I do at home?" / "home remedies"
        if any(p in norm for p in ["home remedy","home remedies","what can i do at home",
                                    "what to do at home","remedy","remedies","natural remedy",
                                    "treat at home","home treatment","home care",
                                    "do at home","can i do","what should i do"]):
            return self._home_remedies(ctx)

        # "Continue" / "I have another question" / "I have more questions"
        if any(p in norm for p in ["continue","i have another question","another question",
                                    "more question","one more question","ask more",
                                    "i have more question","keep going","go on","proceed",
                                    "i have more to ask"]):
            return self._continue_chat()

        # "I have symptoms" (generic — ask them to describe)
        if norm.strip() in ["i have symptoms","i have a symptom","i have some symptoms",
                             "i have problem","i have a problem","i am not well",
                             "i am sick","i am ill"] or norm.strip() == "i have symptoms":
            return self._ask_more_symptoms(ctx)

        # "How to sleep better?" / sleep tips
        if any(p in norm for p in ["sleep better","improve sleep","sleep tips",
                                    "how to sleep","sleep well","good sleep",
                                    "sleep hygiene","cannot sleep well"]):
            return self._sleep_tips()

        # "Stress management tips" explicit
        if any(p in norm for p in ["stress management","manage stress","reduce stress",
                                    "stress tips","stress relief","cope with stress"]):
            return self._mental_health("stress")

        # "Call emergency services" / emergency contacts (NOT a real emergency)
        if any(p in norm for p in ["call emergency services","emergency number",
                                    "emergency contact","emergency contacts",
                                    "what is emergency number","ambulance number",
                                    "contact doctor","doctor number","emergency service",
                                    "emergency helpline","emergency phone"]) or \
           (re.search(r"\bcall\b", norm) and "emergency" in norm):
            return self._emergency_contacts()

        # "Ask about another emergency" / other first aid
        if any(p in norm for p in ["another emergency","other emergency","other first aid",
                                    "more first aid","different emergency","other accident",
                                    "first aid menu","list of first aid","all first aid"]):
            return self._first_aid_menu()

        # "What medicines can I take?" / medicine for symptom
        if any(p in norm for p in ["what medicine","which medicine","what tablet",
                                    "what pill","medicine for","tablet for","pill for",
                                    "what to take","what drug","what medication"]):
            return self._medicine_for_symptom(ctx)

        # BMI
        has_bmi = any(p in norm for p in ["bmi","body mass index","calculate bmi","check bmi","am i overweight","am i obese"])
        has_wh  = bool(re.search(r'\d+\s*(?:kg|kgs)', norm) and re.search(r'\d+\s*(?:cm|feet|ft)', norm))
        if has_bmi or has_wh:
            r = self._bmi_calc(norm)
            return r if r else self._bmi_guide()

        # Mental health
        if any(p in norm for p in ["stress","anxiety","anxious","depression","depress","sad","mental health",
                                    "feeling low","feeling down","hopeless","lonely","panic","worried",
                                    "nervous","mood","crying","cry","upset","emotional"]):
            return self._mental_health(norm)

        # Medicine
        if any(p in norm for p in ["medicine","medication","drug","tablet","pill",
                                    "paracetamol","ibuprofen","aspirin","antibiotic",
                                    "what medicine","which medicine","can i take"]):
            return self._medicine(norm)

        # Diet
        if any(re.search(r"\b" + re.escape(p) + r"\b", norm) for p in [
                "diet","food","nutrition","what to eat","healthy food",
                "weight loss","lose weight","gain weight"]) or norm in ["eat","eating"]:
            return self._diet(norm)

        # Exercise
        if any(p in norm for p in ["exercise","workout","fitness","gym","walk",
                                    "running","yoga","physical activity"]):
            return self._exercise()

        # First aid
        fa = self._first_aid(norm)
        if fa:
            return fa

        # FAQ
        faq = self._faq(norm)
        if faq:
            return faq

        # Health tip
        if any(w in norm for w in ["tip","advice","suggestion","healthy","wellness",
                                    "how to stay healthy","healthy lifestyle","good habit"]):
            return self._health_tip()

        # ── Symptom detection (3-layer) ────────────────────────────────────────
        symptoms = self._detect_symptoms(norm)
        if symptoms:
            ctx["symptoms"].extend([s[0] for s in symptoms])
            ctx["last_topic"] = "symptoms"
            duration = extract_duration(norm)
            severity = extract_severity_words(norm)
            if len(symptoms) == 1:
                return self._single_symptom(symptoms[0], duration, severity)
            return self._multi_symptom(symptoms, duration, severity)

        # Vague / general unwell
        vague = self._vague(norm)
        if vague:
            return vague

        return self._unknown(norm)

    def reset_session(self, sid: str):
        self.sessions.pop(sid, None)

    # ── Helpers ────────────────────────────────────────────────────────────────
    @staticmethod
    def _matches(text: str, keywords: List[str]) -> bool:
        """Match keywords as whole words to avoid false positives."""
        for kw in keywords:
            # Use word boundary for single words, substring for phrases
            if " " in kw:
                if kw in text:
                    return True
            else:
                if re.search(r"\b" + re.escape(kw) + r"\b", text):
                    return True
        return False

    @staticmethod
    def _is_emergency(text: str) -> bool:
        # Exclude conversational phrases that contain emergency-related words
        # but are clearly not real emergencies
        non_emergency_phrases = [
            "call emergency services", "emergency number", "emergency contact",
            "emergency contacts", "ask about another emergency", "other emergency",
            "first aid menu", "list of first aid", "all first aid",
            "another emergency", "more first aid", "emergency service",
            "what is emergency", "emergency helpline", "emergency phone",
        ]
        if any(p in text for p in non_emergency_phrases):
            return False
        return any(kw in text for kw in EMERGENCY_KEYWORDS)

    def _detect_symptoms(self, text: str) -> List[tuple]:
        found = {}
        # Layer 1: direct keyword
        for sym, data in SYMPTOM_DISEASE_MAP.items():
            if re.search(r"\b" + re.escape(sym) + r"\b", text):
                found[sym] = data
        # Layer 2: alias phrases
        from chatbot.knowledge_base import SYMPTOM_ALIASES
        for sym, aliases in SYMPTOM_ALIASES.items():
            if sym in found:
                continue
            for alias in aliases:
                if alias in text:
                    found[sym] = SYMPTOM_DISEASE_MAP[sym]
                    break
        # Layer 3: free-text NLP (body parts + feeling words)
        nlp_syms = extract_symptoms_from_freetext(text)
        for sym in nlp_syms:
            if sym not in found and sym in SYMPTOM_DISEASE_MAP:
                found[sym] = SYMPTOM_DISEASE_MAP[sym]
        return list(found.items())

    # ── Response builders ──────────────────────────────────────────────────────

    def _emergency(self) -> Dict[str, Any]:
        contacts = "\n".join(f"• **{k}:** {v}" for k, v in EMERGENCY_CONTACTS.items())
        return {
            "response": (
                "🚨 **This sounds like a medical emergency!**\n\n"
                "Please do the following **right now**:\n"
                "• **Call 911** (or your local emergency number) immediately\n"
                "• Do NOT wait — go to the nearest hospital\n"
                "• Stay on the line with emergency services\n\n"
                f"**Emergency Contacts:**\n{contacts}\n\n"
                "I am a chatbot and cannot replace emergency care. Please get help immediately. 🙏"
            ),
            "type": "emergency", "suggestions": []
        }

    def _greeting(self) -> Dict[str, Any]:
        msgs = [
            "Hello! 👋 I'm MediBot. Just tell me what's bothering you in simple words and I'll help!",
            "Hi there! 😊 Describe how you're feeling — like *'my head hurts'* or *'I have fever'* — and I'll guide you.",
            "Hey! Welcome to MediBot 🩺 Tell me your problem in simple English — no medical terms needed!",
            "Hello! I'm here to help. Just type what you're feeling — I understand simple everyday language! 😊",
        ]
        return {
            "response": random.choice(msgs),
            "type": "greeting",
            "suggestions": ["My head hurts badly","I have fever and cough","Stomach pain since morning","I feel very weak"]
        }

    def _farewell_confirm(self) -> Dict[str, Any]:
        return {
            "response": (
                "It was great talking with you! 😊\n\n"
                "Would you like to **end the chat** or do you have **more questions**?\n\n"
                "Say *'yes, end'* to finish or ask anything to continue."
            ),
            "type": "farewell_confirm",
            "suggestions": ["Yes, end the chat","I have more questions","Give me a health tip"]
        }

    def _ask_end_or_continue(self) -> Dict[str, Any]:
        return {
            "response": (
                "Sure! 😊 Are you done for now, or would you like to continue?\n\n"
                "• Say **'Yes, end'** to finish\n"
                "• Or just ask anything to keep going"
            ),
            "type": "end_confirm",
            "suggestions": ["Yes, end the chat","Continue","I have another question"]
        }

    def _end_chat(self) -> Dict[str, Any]:
        return {
            "response": (
                "**Thank you for using MediBot! 🩺**\n\n"
                "I hope I was helpful today. A few reminders:\n\n"
                "• Always consult a real doctor for serious concerns\n"
                "• Stay hydrated and get enough rest 💧😴\n"
                "• Take care of your mental health too 🧠\n\n"
                "**Wishing you good health! 💙**\n\n"
                "Click **New Chat** above to start a new consultation anytime."
            ),
            "type": "end_chat", "suggestions": []
        }

    def _thanks(self) -> Dict[str, Any]:
        msgs = [
            "You're welcome! 😊 Feel free to ask anything else. Stay healthy!",
            "Happy to help! 💙 I'm right here if you have more questions.",
            "Glad I could help! 🌟 Take care of yourself.",
            "No problem at all! 👍 Come back anytime.",
        ]
        return {
            "response": random.choice(msgs),
            "type": "acknowledgment",
            "suggestions": ["I have another question","Give me a health tip","What is normal blood pressure?"]
        }

    def _help(self) -> Dict[str, Any]:
        return {
            "response": (
                "**🩺 Here's what I can help you with:**\n\n"
                "**1. Symptom Check** — Just describe how you feel!\n"
                "   *e.g. 'my head hurts', 'body feeling hot', 'stomach pain since morning'*\n\n"
                "**2. First Aid** — Ask what to do in an emergency\n"
                "   *e.g. 'first aid for burns', 'what to do for choking'*\n\n"
                "**3. Health Numbers** — Ask about normal values\n"
                "   *e.g. 'what is normal blood pressure?', 'what is BMI?'*\n\n"
                "**4. Mental Health** — Stress, anxiety, depression support\n"
                "   *e.g. 'I feel stressed', 'I have anxiety'*\n\n"
                "**5. BMI Calculator** — *'my weight is 70 kg height 170 cm'*\n\n"
                "**6. Medicine Info** — Paracetamol, Ibuprofen, Antibiotics\n\n"
                "**7. Diet & Exercise** — Healthy living tips\n\n"
                "💬 **Just type how you feel in simple English — no medical terms needed!**"
            ),
            "type": "help",
            "suggestions": ["My stomach hurts","I have a bad headache","First aid for bleeding","Give me a health tip"]
        }

    def _single_symptom(self, symptom_data: tuple, duration: Optional[str], severity: str) -> Dict[str, Any]:
        symptom, data = symptom_data
        sev_emoji = {"mild": "🟢", "moderate": "🟡", "high": "🔴"}.get(data["severity"], "🔵")
        sev_text  = {"mild": "Usually not serious, but keep an eye on it.",
                     "moderate": "Pay attention — see a doctor if it doesn't improve.",
                     "high": "This can be serious. Please consult a doctor soon."}.get(data["severity"], "")

        conditions = "\n".join(f"   • {c}" for c in data["possible_conditions"][:5])
        remedies   = "\n".join(f"   • {r}" for r in data["home_remedies"])

        dur_note = f"\n\n📅 **Duration noted:** {duration} — if symptoms persist beyond 2–3 days, please see a doctor." if duration else ""
        sev_note = "\n\n⚠️ **You mentioned this is severe** — please consider seeing a doctor soon." if severity == "severe" else ""

        return {
            "response": (
                f"**{sev_emoji} I understand you have: {symptom.title()}**\n\n"
                f"**What it means:**\n{data['description']}\n\n"
                f"**Severity level:** {data['severity'].title()} — {sev_text}\n\n"
                f"**This could be related to:**\n{conditions}\n\n"
                f"**What you can do at home:**\n{remedies}\n\n"
                f"**Medical advice:**\n{data['advice']}"
                f"{dur_note}{sev_note}\n\n"
                "⚠️ *This is general information only. Please see a doctor for proper diagnosis.*"
            ),
            "type": "symptom_analysis",
            "suggestions": ["I have other symptoms too","When should I see a doctor?","Give me a health tip"]
        }

    def _multi_symptom(self, symptoms_data: List[tuple], duration: Optional[str], severity: str) -> Dict[str, Any]:
        names      = [s[0].title() for s in symptoms_data]
        severities = [d["severity"] for _, d in symptoms_data]
        all_conds  = [set(d["possible_conditions"]) for _, d in symptoms_data]
        common     = set.intersection(*all_conds) if len(all_conds) > 1 else set()

        response = f"**🔍 I can see you have multiple symptoms: {', '.join(names)}**\n\n"

        if common:
            response += "**These symptoms together may point to:**\n"
            response += "\n".join(f"   • {c}" for c in list(common)[:4])
            response += "\n\n"

        response += "**Quick summary:**\n\n"
        for sym, data in symptoms_data[:4]:
            e = {"mild":"🟢","moderate":"🟡","high":"🔴"}.get(data["severity"],"🔵")
            response += f"{e} **{sym.title()}** — {data['description']}\n\n"

        if "high" in severities:
            response += "🔴 **One or more symptoms could be serious. Please see a doctor soon.**\n\n"

        if duration:
            response += f"📅 **Duration:** {duration} — if not improving, please consult a doctor.\n\n"

        response += (
            "**General advice:**\n"
            "   • Rest and drink plenty of water\n"
            "   • Do not ignore worsening symptoms\n"
            "   • Avoid self-medication\n"
            "   • See a doctor if symptoms last more than 2 days\n\n"
            "⚠️ *Multiple symptoms need proper medical evaluation. Please consult a doctor.*"
        )
        return {
            "response": response,
            "type": "symptom_analysis",
            "suggestions": ["When should I see a doctor?","What can I do at home?","Give me a health tip"]
        }

    def _vague(self, text: str) -> Optional[Dict[str, Any]]:
        vague_patterns = [
            "not feeling well","not feeling good","feeling bad","feeling unwell",
            "i am sick","i am ill","i feel sick","i feel bad","i feel unwell",
            "something is wrong","body is not well","not well","feeling off",
            "under the weather","not okay","not ok","feeling terrible",
            "not good","feel bad","feel terrible","feel awful","feel horrible",
            "body problem","health problem","health issue","not healthy",
        ]
        if any(p in text for p in vague_patterns):
            return {
                "response": (
                    "I'm sorry to hear you're not feeling well. 😟\n\n"
                    "To help you better, could you tell me **where exactly** you have the problem?\n\n"
                    "For example:\n"
                    "• *'My head hurts'*\n"
                    "• *'I have stomach pain'*\n"
                    "• *'I have fever and cough'*\n"
                    "• *'My back is hurting since 2 days'*\n"
                    "• *'Body feeling hot suddenly'*\n\n"
                    "Just describe it in simple words — I'll understand! 😊"
                ),
                "type": "clarification",
                "suggestions": ["My head hurts","I have stomach pain","I have fever","I feel very tired"]
            }
        return None

    def _ask_more_symptoms(self, ctx: Dict) -> Dict[str, Any]:
        prev = ctx.get("symptoms", [])
        prev_text = f" (you already mentioned: {', '.join(set(prev[-3:]))})" if prev else ""
        return {
            "response": (
                f"Of course! Please tell me your other symptoms{prev_text}. 😊\n\n"
                "Just describe them in simple words, for example:\n"
                "• *'I also have a headache'*\n"
                "• *'My stomach is also hurting'*\n"
                "• *'I feel dizzy too'*\n"
                "• *'I have fever and cough'*\n\n"
                "I'll analyze all your symptoms together!"
            ),
            "type": "clarification",
            "suggestions": ["I also have a headache","I feel dizzy too","I have fever","I feel very weak"]
        }

    def _home_remedies(self, ctx: Dict) -> Dict[str, Any]:
        recent = ctx.get("symptoms", [])
        if recent:
            sym = recent[-1]
            if sym in SYMPTOM_DISEASE_MAP:
                data = SYMPTOM_DISEASE_MAP[sym]
                remedies = "\n".join(f"   • {r}" for r in data["home_remedies"])
                return {
                    "response": (
                        f"**🏠 Home Remedies for {sym.title()}:**\n\n"
                        f"{remedies}\n\n"
                        f"**Additional advice:**\n{data['advice']}\n\n"
                        "⚠️ *Home remedies provide temporary relief. See a doctor if symptoms persist or worsen.*"
                    ),
                    "type": "symptom_analysis",
                    "suggestions": ["When should I see a doctor?","Give me a health tip","I have other symptoms too"]
                }
        return {
            "response": (
                "**🏠 General Home Care Tips:**\n\n"
                "• 💧 Drink plenty of water and stay hydrated\n"
                "• 😴 Get adequate rest — sleep helps the body heal\n"
                "• 🌡️ Monitor your temperature if you have fever\n"
                "• 🍵 Warm fluids like ginger tea or soup can help\n"
                "• 🚫 Avoid spicy, oily, or heavy foods when unwell\n"
                "• 💊 Take OTC medicines as directed on the label\n\n"
                "Tell me your specific symptom for targeted home remedies!\n\n"
                "⚠️ *If symptoms are severe or last more than 2–3 days, please see a doctor.*"
            ),
            "type": "health_tip",
            "suggestions": ["I have a headache","I have fever","I have stomach pain","When should I see a doctor?"]
        }

    def _continue_chat(self) -> Dict[str, Any]:
        return {
            "response": (
                "Of course! 😊 I'm here to help. What would you like to know?\n\n"
                "You can:\n"
                "• Describe a symptom — *'my head hurts'*, *'I have fever'*\n"
                "• Ask for first aid — *'first aid for burns'*\n"
                "• Ask a health question — *'what is normal blood pressure?'*\n"
                "• Get a health tip — *'give me a health tip'*"
            ),
            "type": "continue",
            "suggestions": ["I have a symptom","Give me a health tip","First aid guide","What is normal BMI?"]
        }

    def _sleep_tips(self) -> Dict[str, Any]:
        return {
            "response": (
                "**😴 How to Sleep Better — Practical Tips:**\n\n"
                "**Before bed:**\n"
                "   • Go to bed and wake up at the same time every day\n"
                "   • Avoid screens (phone, TV) 30–60 minutes before sleep\n"
                "   • Keep your bedroom cool, dark, and quiet\n"
                "   • Avoid caffeine after 2 PM\n"
                "   • Avoid heavy meals within 2 hours of bedtime\n\n"
                "**Relaxation techniques:**\n"
                "   • Try deep breathing or meditation\n"
                "   • Read a book (not on a screen)\n"
                "   • Take a warm shower before bed\n"
                "   • Write down tomorrow's tasks to clear your mind\n\n"
                "**During the day:**\n"
                "   • Exercise regularly (but not too close to bedtime)\n"
                "   • Get natural sunlight in the morning\n"
                "   • Limit long naps (max 20 minutes)\n\n"
                "**See a doctor if** you've had sleep problems for more than a month.\n\n"
                "💡 *Adults need 7–9 hours of quality sleep per night.*"
            ),
            "type": "health_tip",
            "suggestions": ["Give me a health tip","I feel tired","Stress management tips"]
        }

    def _emergency_contacts(self) -> Dict[str, Any]:
        contacts = "\n".join(f"• **{k}:** {v}" for k, v in EMERGENCY_CONTACTS.items())
        return {
            "response": (
                "**📞 Emergency & Medical Contacts:**\n\n"
                f"{contacts}\n\n"
                "**When to call emergency services:**\n"
                "• Chest pain or difficulty breathing\n"
                "• Unconsciousness or unresponsiveness\n"
                "• Severe bleeding that won't stop\n"
                "• Signs of stroke (face drooping, arm weakness, speech difficulty)\n"
                "• Suspected poisoning or overdose\n\n"
                "⚠️ *In a life-threatening emergency, always call 911 (or your local number) first.*"
            ),
            "type": "advice",
            "suggestions": ["First aid for heart attack","First aid for stroke","I have symptoms"]
        }

    def _first_aid_menu(self) -> Dict[str, Any]:
        return {
            "response": (
                "**🚑 First Aid Topics I Can Help With:**\n\n"
                "Click any topic or type it:\n\n"
                "• **Heart Attack** — *'first aid for heart attack'*\n"
                "• **Stroke** — *'first aid for stroke'*\n"
                "• **Burns** — *'first aid for burns'*\n"
                "• **Choking** — *'first aid for choking'*\n"
                "• **Bleeding** — *'first aid for bleeding'*\n"
                "• **Fracture** — *'first aid for fracture'*\n"
                "• **Seizure** — *'first aid for seizure'*\n\n"
                "Which one would you like to know about?"
            ),
            "type": "first_aid",
            "suggestions": ["First aid for heart attack","First aid for burns","First aid for choking","First aid for stroke"]
        }

    def _medicine_for_symptom(self, ctx: Dict) -> Dict[str, Any]:
        recent = ctx.get("symptoms", [])
        sym_text = f" for {recent[-1]}" if recent else ""
        return {
            "response": (
                f"**💊 Medicine Information{sym_text.title()}:**\n\n"
                "⚠️ **Important:** I can only provide general information. Always consult a doctor or pharmacist before taking any medicine.\n\n"
                "**Common OTC medicines:**\n"
                "   • **Fever / Pain:** Paracetamol (500mg–1000mg every 4–6 hrs)\n"
                "   • **Inflammation / Pain:** Ibuprofen (200–400mg with food)\n"
                "   • **Cough:** Honey + warm water, or OTC cough syrup\n"
                "   • **Sore Throat:** Throat lozenges, warm salt water gargle\n"
                "   • **Diarrhea:** ORS (Oral Rehydration Solution), probiotics\n"
                "   • **Nausea:** Ginger tea, or OTC anti-nausea medicine\n\n"
                "**Never take:**\n"
                "   • Antibiotics without a prescription\n"
                "   • Someone else's prescription medicine\n"
                "   • Expired medicines\n\n"
                "Ask me about a specific medicine: *'tell me about paracetamol'*"
            ),
            "type": "medicine",
            "suggestions": ["Tell me about paracetamol","Tell me about ibuprofen","When should I see a doctor?"]
        }

    def _unknown(self, text: str) -> Dict[str, Any]:
        return {
            "response": (
                "I want to help, but I'm not sure I understood that. 🤔\n\n"
                "Here are some ways to describe your problem:\n\n"
                "• **Body part + problem:** *'my head hurts'*, *'stomach pain'*, *'chest is tight'*\n"
                "• **Feeling words:** *'body feeling hot'*, *'feeling very weak'*, *'feeling dizzy'*\n"
                "• **Duration:** *'fever since 2 days'*, *'cough for a week'*\n"
                "• **First aid:** *'first aid for burns'*\n"
                "• **Health info:** *'what is normal blood pressure?'*\n\n"
                "💬 **Just type how you feel — I understand simple everyday English!**"
            ),
            "type": "unknown",
            "suggestions": ["I have a headache","My stomach hurts","First aid for burns","Give me a health tip"]
        }

    def _see_doctor(self, ctx: Dict) -> Dict[str, Any]:
        recent = ctx.get("symptoms", [])
        intro  = f"Based on your symptoms ({', '.join(set(recent[-3:]))}), here's when to see a doctor:" if recent else "Here are signs you should see a doctor:"
        return {
            "response": (
                f"**🩺 {intro}**\n\n"
                "**See a doctor soon if:**\n"
                "• Symptoms last more than 2–3 days without improvement\n"
                "• Pain is getting worse, not better\n"
                "• You have a high fever (above 103°F / 39.4°C)\n"
                "• You feel very weak or cannot do daily activities\n"
                "• You have difficulty breathing or chest pain\n\n"
                "**Go to emergency immediately if:**\n"
                "• Chest pain or pressure\n"
                "• Difficulty breathing\n"
                "• Sudden severe headache\n"
                "• Unconsciousness or confusion\n"
                "• Uncontrolled bleeding\n\n"
                "**For mild symptoms:** rest, stay hydrated, monitor for 24–48 hours.\n\n"
                "💬 When in doubt — always see a doctor. Better safe than sorry!"
            ),
            "type": "advice",
            "suggestions": ["Give me home remedies","What medicines can I take?","Give me a health tip"]
        }

    def _first_aid(self, text: str) -> Optional[Dict[str, Any]]:
        triggers = {
            "heart attack": ["heart attack","cardiac arrest","heart stopped","heart problem emergency"],
            "choking":      ["choking","choked","something stuck in throat","food stuck in throat","stuck in throat"],
            "burns":        ["burn","burns","burnt","scalded","fire burn","hot water burn","got burned"],
            "bleeding":     ["bleeding","blood coming out","cut and bleeding","wound bleeding","blood not stopping","heavy bleeding"],
            "fracture":     ["fracture","broken bone","bone broken","bone fracture","bone crack","bone break"],
            "seizure":      ["seizure","fits","convulsion","epilepsy attack","shaking uncontrollably","body shaking"],
            "stroke":       ["stroke","face drooping","arm weak suddenly","sudden speech problem","face numb"],
        }
        for condition, kws in triggers.items():
            if any(k in text for k in kws):
                info  = FIRST_AID[condition]
                steps = "\n".join(f"{i+1}. {s}" for i, s in enumerate(info["steps"]))
                return {
                    "response": (
                        f"**🚑 First Aid — {condition.title()}:**\n\n"
                        f"{steps}\n\n"
                        f"⚠️ **Important:** {info['warning']}\n\n"
                        "First aid is temporary. Please call a doctor or go to hospital immediately."
                    ),
                    "type": "first_aid",
                    "suggestions": ["Call emergency services","Ask about another emergency","I have symptoms"]
                }
        return None

    def _faq(self, text: str) -> Optional[Dict[str, Any]]:
        triggers = {
            "blood pressure": ["blood pressure","normal bp","what is normal bp","bp range","blood pressure range","normal blood pressure"],
            "blood sugar":    ["blood sugar","sugar level","normal sugar","glucose level","blood glucose","sugar range","normal blood sugar"],
            "bmi":            ["what is bmi","how to calculate bmi","normal weight","ideal weight","bmi range"],
            "heart rate":     ["heart rate","pulse rate","normal heart rate","normal pulse","how fast should heart beat","heartbeat","normal heartbeat"],
            "temperature":    ["normal temperature","body temperature","normal body temp","what is normal temperature","fever temperature","normal temp"],
            "oxygen saturation": ["oxygen level","spo2","oxygen saturation","normal oxygen","blood oxygen","pulse oximeter","normal spo2"],
            "cholesterol":    ["cholesterol","normal cholesterol","ldl","hdl","good cholesterol","bad cholesterol","cholesterol level"],
            "calories":       ["calories","how many calories","daily calories","calorie intake","how much to eat","caloric needs"],
            "vaccination":    ["vaccine","vaccination","which vaccine","what vaccines","immunization","shots needed","which injection"],
            "sleep":          ["how much sleep","hours of sleep","sleep hours","sleep duration","how long to sleep","sleep needed","sleep requirement","how many hours sleep"],
        }
        for topic, kws in triggers.items():
            if any(k in text for k in kws):
                return {
                    "response": f"**📊 {topic.title()}**\n\n{MEDICAL_FAQS[topic]}\n\nWould you like to know anything else?",
                    "type": "faq",
                    "suggestions": ["Tell me about blood sugar","What is normal BMI?","Give me a health tip"]
                }
        return None

    def _health_tip(self) -> Dict[str, Any]:
        tip = random.choice(HEALTH_TIPS)
        return {
            "response": f"**💡 Health Tip:**\n\n{tip}\n\nWant another tip or have a health question?",
            "type": "health_tip",
            "suggestions": ["Give me another tip","I have a symptom","What is normal blood pressure?"]
        }

    def _bmi_guide(self) -> Dict[str, Any]:
        return {
            "response": (
                "**⚖️ BMI Calculator**\n\n"
                "To calculate your BMI, tell me your weight and height.\n\n"
                "👉 Type: *'My weight is 70 kg and height is 170 cm'*\n\n"
                "**BMI Ranges:**\n"
                "   • 🔵 Underweight: Below 18.5\n"
                "   • 🟢 Normal: 18.5 – 24.9\n"
                "   • 🟡 Overweight: 25 – 29.9\n"
                "   • 🔴 Obese: 30 and above\n\n"
                "BMI is a general indicator. Consult a doctor for a full assessment."
            ),
            "type": "bmi",
            "suggestions": ["My weight is 70 kg and height is 170 cm","My weight is 60 kg and height is 160 cm","Give me diet advice"]
        }

    def _bmi_calc(self, text: str) -> Optional[Dict[str, Any]]:
        wm = re.search(r'(\d+(?:\.\d+)?)\s*(?:kg|kgs|kilogram)', text)
        hm = re.search(r'(\d+(?:\.\d+)?)\s*(?:cm|centimeter)', text)
        fm = re.search(r'(\d+)\s*(?:feet|ft|foot)', text)
        im = re.search(r'(\d+)\s*(?:inch|inches|in\b)', text)
        w  = float(wm.group(1)) if wm else None
        h  = float(hm.group(1)) if hm else None
        if fm and not h:
            h = int(fm.group(1)) * 30.48 + (int(im.group(1)) * 2.54 if im else 0)
        if not w or not h:
            return None
        bmi = round(w / (h / 100) ** 2, 1)
        if bmi < 18.5:   cat, e, adv = "Underweight", "🔵", "You may need to increase calorie intake. Consult a nutritionist."
        elif bmi < 25:   cat, e, adv = "Normal Weight", "🟢", "Great! Maintain your healthy lifestyle."
        elif bmi < 30:   cat, e, adv = "Overweight", "🟡", "Consider a balanced diet and regular exercise."
        else:            cat, e, adv = "Obese", "🔴", "Please consult a doctor. Obesity increases risk of diabetes and heart disease."
        return {
            "response": (
                f"**⚖️ Your BMI Result:**\n\n"
                f"   • Weight: {w} kg  |  Height: {h:.0f} cm\n"
                f"   • **BMI: {bmi}** {e}\n"
                f"   • Category: **{cat}**\n\n"
                f"**What this means:** {adv}\n\n"
                "⚠️ *BMI is a screening tool, not a diagnosis. Consult a doctor for a complete assessment.*"
            ),
            "type": "bmi_result",
            "suggestions": ["Give me diet advice","Exercise tips","When should I see a doctor?"]
        }

    def _mental_health(self, text: str) -> Dict[str, Any]:
        if any(w in text for w in ["suicide","kill myself","end my life","want to die","no reason to live"]):
            return {
                "response": (
                    "💙 **I hear you, and I'm concerned about you.**\n\n"
                    "Please reach out for help right now:\n"
                    "• **Suicide & Crisis Lifeline: 988** (call or text, US)\n"
                    "• **Crisis Text Line:** Text HOME to 741741\n"
                    "• **International:** findahelpline.com\n\n"
                    "You are not alone. Trained counselors are available 24/7. 🙏"
                ),
                "type": "emergency", "suggestions": []
            }
        if any(w in text for w in ["panic attack","panic","anxiety","anxious","nervous"]):
            return {
                "response": (
                    "**🧘 Managing Anxiety & Panic:**\n\n"
                    "**Try the 4-7-8 breathing technique right now:**\n"
                    "1. Breathe IN for 4 seconds\n"
                    "2. HOLD for 7 seconds\n"
                    "3. Breathe OUT slowly for 8 seconds\n"
                    "4. Repeat 3–4 times\n\n"
                    "**Other helpful strategies:**\n"
                    "   • Ground yourself — name 5 things you can see\n"
                    "   • Splash cold water on your face\n"
                    "   • Call someone you trust\n"
                    "   • Avoid caffeine and alcohol\n\n"
                    "**See a doctor if** panic attacks are frequent or affecting daily life.\n\n"
                    "💙 You're doing great by reaching out. It takes courage."
                ),
                "type": "mental_health",
                "suggestions": ["Give me a health tip","How to sleep better?","Stress management tips"]
            }
        if any(w in text for w in ["stress","stressed","overwhelmed","pressure"]):
            return {
                "response": (
                    "**🧘 Stress Management Tips:**\n\n"
                    "**Quick relief (do right now):**\n"
                    "   • Take 5 deep, slow breaths\n"
                    "   • Step outside for 10 minutes\n"
                    "   • Drink a glass of water\n\n"
                    "**Daily habits to reduce stress:**\n"
                    "   • Exercise for 30 minutes daily\n"
                    "   • Limit news and social media\n"
                    "   • Talk to a friend or family member\n"
                    "   • Practice meditation or yoga\n"
                    "   • Maintain a regular sleep schedule\n\n"
                    "**Seek help if** stress is affecting your sleep or work for more than 2 weeks.\n\n"
                    "💙 It's okay to ask for help. You're not alone."
                ),
                "type": "mental_health",
                "suggestions": ["How to sleep better?","Exercise tips","Give me a health tip"]
            }
        return {
            "response": (
                "**💙 Mental Health Matters**\n\n"
                "It's completely okay to not feel okay sometimes. Here are things that help:\n\n"
                "**Daily mental wellness habits:**\n"
                "   • Talk to someone you trust about how you feel\n"
                "   • Get regular physical exercise — it boosts mood\n"
                "   • Maintain a consistent sleep schedule\n"
                "   • Limit alcohol and avoid drugs\n"
                "   • Practice gratitude — write 3 good things daily\n"
                "   • Spend time in nature\n\n"
                "**When to seek professional help:**\n"
                "   • Persistent sadness for 2+ weeks\n"
                "   • Inability to do daily activities\n"
                "   • Thoughts of self-harm\n\n"
                "**Resources:** Crisis Line: **988** | Text HOME to **741741**\n\n"
                "💙 Seeking help is a sign of strength, not weakness."
            ),
            "type": "mental_health",
            "suggestions": ["Stress management tips","How to sleep better?","Exercise tips"]
        }

    def _medicine(self, text: str) -> Dict[str, Any]:
        meds = {
            "paracetamol": "**💊 Paracetamol (Acetaminophen)**\n\n**Used for:** Fever, mild to moderate pain\n**Dose:** 500mg–1000mg every 4–6 hours (max 4g/day)\n**Avoid if:** Liver disease or heavy alcohol use\n**Side effects:** Rare at normal doses; overdose causes liver damage",
            "ibuprofen":   "**💊 Ibuprofen**\n\n**Used for:** Pain, fever, inflammation\n**Dose:** 200–400mg every 4–6 hours with food\n**Avoid if:** Stomach ulcers, kidney problems, pregnancy\n**Side effects:** Stomach upset — always take with food",
            "aspirin":     "**💊 Aspirin**\n\n**Used for:** Pain, fever; low-dose for heart disease prevention\n**Do NOT give to children** under 16 (risk of Reye's syndrome)\n**Avoid if:** Bleeding disorders or blood thinners\n**Side effects:** Stomach irritation, bleeding risk",
            "antibiotic":  "**💊 Antibiotics — Important Information**\n\n• Treat **bacterial infections only** — NOT colds or flu\n• **Always complete the full course** even if you feel better\n• **Never take leftover antibiotics** or someone else's prescription\n• Common types: Amoxicillin, Azithromycin, Ciprofloxacin\n\n⚠️ **Antibiotics require a doctor's prescription.**",
        }
        for med, info in meds.items():
            if med in text:
                return {
                    "response": info + "\n\n⚠️ *Always consult a pharmacist or doctor before taking any medication.*",
                    "type": "medicine",
                    "suggestions": ["What is normal blood pressure?","Give me a health tip","When should I see a doctor?"]
                }
        return {
            "response": (
                "**💊 Medicine Safety Guidelines**\n\n"
                "**Golden rules:**\n"
                "   • Never self-medicate with prescription drugs\n"
                "   • Always read the label and follow dosage instructions\n"
                "   • Tell your doctor about ALL medicines you take\n"
                "   • Don't share medications with others\n"
                "   • Check expiry dates before taking any medicine\n\n"
                "**Ask me about:** Paracetamol, Ibuprofen, Aspirin, Antibiotics\n\n"
                "⚠️ *Always consult a licensed pharmacist or doctor for medication advice.*"
            ),
            "type": "medicine",
            "suggestions": ["Tell me about paracetamol","Tell me about ibuprofen","When should I see a doctor?"]
        }

    def _diet(self, text: str) -> Dict[str, Any]:
        if any(w in text for w in ["lose weight","weight loss","reduce weight","slim down","fat"]):
            return {
                "response": (
                    "**🥗 Healthy Weight Loss Tips**\n\n"
                    "**Diet:**\n"
                    "   • Eat more vegetables, fruits, and whole grains\n"
                    "   • Reduce sugar, fried food, and processed snacks\n"
                    "   • Control portion sizes — use a smaller plate\n"
                    "   • Drink water before meals to feel fuller\n"
                    "   • Avoid skipping meals — it leads to overeating\n\n"
                    "**Lifestyle:**\n"
                    "   • Exercise at least 30 minutes daily\n"
                    "   • Sleep 7–9 hours — poor sleep increases hunger hormones\n\n"
                    "**Safe weight loss:** 0.5–1 kg per week is healthy.\n\n"
                    "⚠️ *Avoid crash diets. Consult a nutritionist for a personalized plan.*"
                ),
                "type": "diet",
                "suggestions": ["Exercise tips","Give me a health tip","What is normal BMI?"]
            }
        if any(w in text for w in ["gain weight","underweight","too thin","increase weight"]):
            return {
                "response": (
                    "**🍽️ Healthy Weight Gain Tips**\n\n"
                    "**Eat more of:**\n"
                    "   • Nuts, seeds, and nut butters\n"
                    "   • Whole milk, cheese, and yogurt\n"
                    "   • Rice, pasta, bread, and potatoes\n"
                    "   • Eggs, chicken, fish, and legumes\n\n"
                    "**Tips:**\n"
                    "   • Eat 5–6 smaller meals throughout the day\n"
                    "   • Add protein shakes or smoothies\n"
                    "   • Do strength training to build muscle\n\n"
                    "⚠️ *Consult a doctor if you're underweight — it may have an underlying cause.*"
                ),
                "type": "diet",
                "suggestions": ["Exercise tips","What is normal BMI?","Give me a health tip"]
            }
        return {
            "response": (
                "**🥗 Healthy Eating Guide**\n\n"
                "**Eat more of:**\n"
                "   • 🥦 Vegetables (half your plate)\n"
                "   • 🍎 Fresh fruits (2–3 servings/day)\n"
                "   • 🌾 Whole grains (brown rice, oats, whole wheat)\n"
                "   • 🐟 Lean proteins (fish, chicken, legumes, eggs)\n\n"
                "**Limit:**\n"
                "   • 🍬 Sugar and sweets\n"
                "   • 🍟 Fried and processed foods\n"
                "   • 🧂 Excess salt\n"
                "   • 🥤 Sugary drinks and alcohol\n\n"
                "**Daily water intake:** At least 8 glasses (2 liters)\n\n"
                "💡 *Small, consistent changes are better than extreme diets.*"
            ),
            "type": "diet",
            "suggestions": ["Weight loss tips","Weight gain tips","Exercise tips"]
        }

    def _exercise(self) -> Dict[str, Any]:
        return {
            "response": (
                "**🏃 Exercise & Fitness Guide**\n\n"
                "**Recommended weekly activity (WHO guidelines):**\n"
                "   • 150–300 min of moderate activity (brisk walking, cycling)\n"
                "   • OR 75–150 min of vigorous activity (running, swimming)\n"
                "   • Muscle-strengthening exercises 2+ days/week\n\n"
                "**Best exercises for beginners:**\n"
                "   • 🚶 Walking — 30 min daily, easy to start\n"
                "   • 🧘 Yoga — improves flexibility and reduces stress\n"
                "   • 🏊 Swimming — low impact, full body workout\n"
                "   • 💪 Bodyweight exercises — squats, push-ups, planks\n\n"
                "**Tips to stay consistent:**\n"
                "   • Start small — even 10 minutes counts\n"
                "   • Exercise at the same time each day\n"
                "   • Find an activity you enjoy\n\n"
                "⚠️ *Consult a doctor before starting intense exercise if you have a health condition.*"
            ),
            "type": "exercise",
            "suggestions": ["Diet advice","Give me a health tip","What is normal BMI?"]
        }
