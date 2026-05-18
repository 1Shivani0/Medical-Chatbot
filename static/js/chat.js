/**
 * MediBot — Chat Interface v2.1
 * All buttons fully functional, end-chat flow, modals, voice, autocomplete
 */
"use strict";

// ── DOM References ─────────────────────────────────────────────────────────────
const chatContainer     = document.getElementById("chatContainer");
const userInput         = document.getElementById("userInput");
const sendBtn           = document.getElementById("sendBtn");
const typingIndicator   = document.getElementById("typingIndicator");
const charCount         = document.getElementById("charCount");
const resetBtn          = document.getElementById("resetBtn");
const toast             = document.getElementById("toast");
const sidebar           = document.getElementById("sidebar");
const mobileMenuBtn     = document.getElementById("mobileMenuBtn");
const sidebarToggle     = document.getElementById("sidebarToggle");
const autocompletePanel = document.getElementById("autocompletePanel");
const voiceBtn          = document.getElementById("voiceBtn");
const overlay           = document.getElementById("overlay");
const botStatusText     = document.getElementById("botStatusText");

// Modals
const endChatModal     = document.getElementById("endChatModal");
const modalContinueBtn = document.getElementById("modalContinueBtn");
const modalEndBtn      = document.getElementById("modalEndBtn");
const aboutModal       = document.getElementById("aboutModal");
const aboutModalClose  = document.getElementById("aboutModalClose");
const aboutModalOk     = document.getElementById("aboutModalOk");

// Header buttons
const headerHealthTip  = document.getElementById("headerHealthTip");
const headerEndChat    = document.getElementById("headerEndChat");

// Sidebar nav buttons
const navNewChat   = document.getElementById("navNewChat");
const navHealthTip = document.getElementById("navHealthTip");
const navHelp      = document.getElementById("navHelp");
const navAbout     = document.getElementById("navAbout");
const navEndChat   = document.getElementById("navEndChat");

// ── Autocomplete hints ─────────────────────────────────────────────────────────
const HINTS = [
    "I have a fever", "I have a headache", "I have a cough", "I have chest pain",
    "I feel dizzy", "I have back pain", "I have stomach pain", "I feel tired and weak",
    "I have a sore throat", "I have a rash", "I cannot sleep", "I feel nauseous",
    "I have joint pain", "I have shortness of breath", "My head hurts badly",
    "My stomach is upset", "I keep vomiting", "I have loose motions", "I feel very weak",
    "I have high blood pressure", "I am feeling stressed", "I have anxiety",
    "I am feeling sad", "Calculate my BMI", "My weight is 70 kg and height is 170 cm",
    "First aid for burns", "First aid for choking", "First aid for bleeding",
    "First aid for fracture", "First aid for stroke", "First aid for heart attack",
    "What is normal blood pressure?", "What is normal blood sugar?", "What is BMI?",
    "Tell me about paracetamol", "Tell me about ibuprofen", "Tell me about antibiotics",
    "Give me a health tip", "Give me diet advice", "Give me exercise tips",
    "How much water should I drink?", "How many hours of sleep do I need?",
    "When should I see a doctor?", "Is this serious?"
];

// ── State ──────────────────────────────────────────────────────────────────────
let isProcessing      = false;
let selectedHintIndex = -1;
let recognition       = null;
let isListening       = false;
let chatEnded         = false;

// ── Init ───────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    wireAllButtons();
    setupVoice();
    userInput.focus();
});

// ── Wire ALL buttons ───────────────────────────────────────────────────────────
function wireAllButtons() {

    // ── Input field ──────────────────────────────────────────────────────────
    userInput.addEventListener("keydown", onInputKeydown);
    userInput.addEventListener("input",   onInputChange);
    sendBtn.addEventListener("click",     handleSend);

    // ── Header buttons ────────────────────────────────────────────────────────
    headerHealthTip.addEventListener("click", () => sendMessage("Give me a health tip"));
    headerEndChat.addEventListener("click",   openEndChatModal);
    resetBtn.addEventListener("click",        doNewChat);

    // ── Sidebar open/close ────────────────────────────────────────────────────
    // Desktop hamburger in header toggles sidebar
    mobileMenuBtn.addEventListener("click", toggleSidebar);
    // Sidebar × button closes it
    sidebarToggle.addEventListener("click", closeSidebar);
    // Overlay click closes sidebar (mobile)
    overlay.addEventListener("click", closeSidebar);

    // ── Sidebar nav buttons ───────────────────────────────────────────────────
    navNewChat.addEventListener("click", () => {
        closeSidebar();
        doNewChat();
    });

    navHealthTip.addEventListener("click", () => {
        closeSidebar();
        setTimeout(() => sendMessage("Give me a health tip"), 150);
    });

    navHelp.addEventListener("click", () => {
        closeSidebar();
        setTimeout(() => sendMessage("What can you do?"), 150);
    });

    navAbout.addEventListener("click", () => {
        closeSidebar();
        openAboutModal();
    });

    navEndChat.addEventListener("click", () => {
        closeSidebar();
        openEndChatModal();
    });

    // ── All tag buttons (symptoms, first aid, tools, wellness, medicines) ─────
    document.querySelectorAll(".tag-btn[data-msg]").forEach(btn => {
        btn.addEventListener("click", () => {
            const msg = btn.getAttribute("data-msg");
            closeSidebar();
            setTimeout(() => sendMessage(msg), 150);
        });
    });

    // ── Suggestion chips (rendered dynamically — use event delegation) ────────
    chatContainer.addEventListener("click", (e) => {
        const btn = e.target.closest(".suggestion-btn");
        if (btn && !chatEnded) {
            // Use data-msg if present, otherwise use text content
            const msg = btn.getAttribute("data-msg") || btn.textContent.trim();
            sendMessage(msg);
        }
    });

    // ── Feature cards in welcome message ──────────────────────────────────────
    chatContainer.addEventListener("click", (e) => {
        const card = e.target.closest(".feature-card[data-msg]");
        if (card && !chatEnded) {
            sendMessage(card.getAttribute("data-msg"));
        }
    });

    // ── End Chat Modal ────────────────────────────────────────────────────────
    modalContinueBtn.addEventListener("click", closeEndChatModal);
    modalEndBtn.addEventListener("click",      confirmEndChat);
    // Click backdrop to close
    endChatModal.addEventListener("click", (e) => {
        if (e.target === endChatModal) closeEndChatModal();
    });

    // ── About Modal ───────────────────────────────────────────────────────────
    aboutModalClose.addEventListener("click", closeAboutModal);
    aboutModalOk.addEventListener("click",    closeAboutModal);
    aboutModal.addEventListener("click", (e) => {
        if (e.target === aboutModal) closeAboutModal();
    });

    // ── Global keyboard shortcuts ─────────────────────────────────────────────
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            hideAutocomplete();
            closeEndChatModal();
            closeAboutModal();
            closeSidebar();
        }
    });

    // ── Click outside autocomplete ────────────────────────────────────────────
    document.addEventListener("click", (e) => {
        if (!autocompletePanel.contains(e.target) && e.target !== userInput) {
            hideAutocomplete();
        }
    });
}

// ── Core: send a message programmatically ─────────────────────────────────────
function sendMessage(text) {
    if (!text || isProcessing || chatEnded) return;
    userInput.value = text;
    hideAutocomplete();
    handleSend();
}

// ── Core: handle send ──────────────────────────────────────────────────────────
async function handleSend() {
    const message = userInput.value.trim();
    if (!message || isProcessing || chatEnded) return;

    isProcessing = true;
    sendBtn.disabled = true;
    hideAutocomplete();
    setStatus("MediBot is typing…");

    appendUserMessage(message);
    userInput.value = "";
    autoResizeTextarea();
    updateCharCount();
    showTyping();

    try {
        const data = await callAPI(message);
        hideTyping();
        setStatus("AI Medical Assistant • Online");
        appendBotMessage(data);

        // Handle special response types
        if (data.type === "end_chat") {
            chatEnded = true;
            lockInput("Chat ended. Click 'New Chat' to start again.");
        } else if (data.type === "farewell_confirm" || data.type === "end_confirm") {
            // Show end-chat modal after bot message appears
            setTimeout(openEndChatModal, 800);
        }

    } catch (err) {
        hideTyping();
        setStatus("AI Medical Assistant • Online");
        appendBotMessage({
            response: "I'm having trouble connecting right now. Please check your internet and try again. 🔌",
            type: "error",
            suggestions: ["Try again", "Give me a health tip"],
            timestamp: now()
        });
        console.error("Chat API error:", err);
    } finally {
        isProcessing = false;
        if (!chatEnded) {
            sendBtn.disabled = userInput.value.trim().length === 0;
            userInput.focus();
        }
    }
}

async function callAPI(message) {
    const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
    });
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.error || "Server error");
    }
    return res.json();
}

// ── Message rendering ──────────────────────────────────────────────────────────
function appendUserMessage(text) {
    const wrap   = el("div", "message user-message");
    const avatar = el("div", "message-avatar");
    const cont   = el("div", "message-content");
    const bubble = el("div", "message-bubble");
    const time   = el("div", "message-time");

    bubble.textContent = text;
    time.textContent   = now();

    cont.append(bubble, time);
    wrap.append(avatar, cont);
    chatContainer.appendChild(wrap);
    scrollToBottom();
}

function appendBotMessage(data) {
    const wrap   = el("div", "message bot-message");
    const avatar = el("div", "message-avatar");
    avatar.innerHTML = '<i class="fas fa-user-md"></i>';

    const cont   = el("div", "message-content");
    const bubble = el("div", "message-bubble");
    const time   = el("div", "message-time");

    if (data.type) bubble.dataset.type = data.type;
    bubble.innerHTML   = formatText(data.response);
    time.textContent   = data.timestamp || now();

    cont.append(bubble, time);

    // Suggestion chips
    if (data.suggestions && data.suggestions.length > 0) {
        const chips = el("div", "message-suggestions");
        data.suggestions.forEach(s => {
            const btn = el("button", "suggestion-btn");
            btn.textContent = s;
            // click handled by event delegation on chatContainer
            chips.appendChild(btn);
        });
        cont.appendChild(chips);
    }

    wrap.append(avatar, cont);
    chatContainer.appendChild(wrap);
    scrollToBottom();
}

// ── Text formatting ────────────────────────────────────────────────────────────
function formatText(text) {
    if (!text) return "";
    // Escape HTML first
    let s = text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
    // Bold **text**
    s = s.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    // Italic *text*
    s = s.replace(/\*(.*?)\*/g, "<em>$1</em>");
    // Newlines
    s = s.replace(/\n/g, "<br>");
    return s;
}

function escapeHtml(str) {
    return str
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;");
}

// ── Autocomplete ───────────────────────────────────────────────────────────────
function onInputChange() {
    autoResizeTextarea();
    updateCharCount();
    sendBtn.disabled = userInput.value.trim().length === 0 || isProcessing;
    showAutocomplete(userInput.value.trim());
}

function onInputKeydown(e) {
    const items = autocompletePanel.querySelectorAll(".autocomplete-item");
    const acOpen = autocompletePanel.classList.contains("visible") && items.length > 0;

    if (acOpen) {
        if (e.key === "ArrowDown") {
            e.preventDefault();
            selectedHintIndex = Math.min(selectedHintIndex + 1, items.length - 1);
            highlightHint(items);
            return;
        }
        if (e.key === "ArrowUp") {
            e.preventDefault();
            selectedHintIndex = Math.max(selectedHintIndex - 1, -1);
            highlightHint(items);
            return;
        }
        if ((e.key === "Tab" || e.key === "Enter") && selectedHintIndex >= 0) {
            e.preventDefault();
            applyHint(items[selectedHintIndex].dataset.hint);
            return;
        }
    }

    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        hideAutocomplete();
        if (!sendBtn.disabled) handleSend();
    }
    if (e.key === "Escape") hideAutocomplete();
}

function showAutocomplete(query) {
    if (!query || query.length < 2) { hideAutocomplete(); return; }
    const q = query.toLowerCase();
    const matches = HINTS.filter(h => h.toLowerCase().includes(q)).slice(0, 6);
    if (!matches.length) { hideAutocomplete(); return; }

    selectedHintIndex = -1;
    autocompletePanel.innerHTML = "";

    matches.forEach(hint => {
        const item = el("div", "autocomplete-item");
        item.dataset.hint = hint;
        item.setAttribute("role", "option");

        const idx = hint.toLowerCase().indexOf(q);
        if (idx >= 0) {
            item.innerHTML =
                `<i class="fas fa-search"></i>` +
                escapeHtml(hint.slice(0, idx)) +
                `<strong>${escapeHtml(hint.slice(idx, idx + q.length))}</strong>` +
                escapeHtml(hint.slice(idx + q.length));
        } else {
            item.innerHTML = `<i class="fas fa-search"></i>${escapeHtml(hint)}`;
        }

        item.addEventListener("mousedown", (e) => {
            e.preventDefault(); // prevent textarea blur
            applyHint(hint);
        });
        autocompletePanel.appendChild(item);
    });

    autocompletePanel.classList.add("visible");
}

function hideAutocomplete() {
    autocompletePanel.classList.remove("visible");
    autocompletePanel.innerHTML = "";
    selectedHintIndex = -1;
}

function highlightHint(items) {
    items.forEach((item, i) => item.classList.toggle("selected", i === selectedHintIndex));
    if (selectedHintIndex >= 0) items[selectedHintIndex].scrollIntoView({ block: "nearest" });
}

function applyHint(hint) {
    userInput.value = hint;
    hideAutocomplete();
    autoResizeTextarea();
    updateCharCount();
    sendBtn.disabled = false;
    userInput.focus();
}

// ── Voice Input ────────────────────────────────────────────────────────────────
function setupVoice() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
        voiceBtn.title    = "Voice input not supported in this browser";
        voiceBtn.style.opacity = "0.4";
        voiceBtn.disabled = true;
        return;
    }

    recognition = new SR();
    recognition.lang            = "en-US";
    recognition.interimResults  = true;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
        isListening = true;
        voiceBtn.classList.add("listening");
        voiceBtn.innerHTML = '<i class="fas fa-microphone-slash"></i>';
        showToast("🎤 Listening… speak your symptoms", 4000);
    };

    recognition.onresult = (e) => {
        const transcript = Array.from(e.results).map(r => r[0].transcript).join("");
        userInput.value = transcript;
        autoResizeTextarea();
        updateCharCount();
        sendBtn.disabled = !transcript.trim();
        showAutocomplete(transcript.trim());
    };

    recognition.onend = () => {
        isListening = false;
        voiceBtn.classList.remove("listening");
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        if (userInput.value.trim()) {
            setTimeout(() => { hideAutocomplete(); handleSend(); }, 600);
        }
    };

    recognition.onerror = (e) => {
        isListening = false;
        voiceBtn.classList.remove("listening");
        voiceBtn.innerHTML = '<i class="fas fa-microphone"></i>';
        if (e.error !== "no-speech") showToast("Voice error. Please type instead.");
    };

    voiceBtn.addEventListener("click", () => {
        if (chatEnded) return;
        isListening ? recognition.stop() : (userInput.value = "", recognition.start());
    });
}

// ── Typing indicator ───────────────────────────────────────────────────────────
function showTyping() { typingIndicator.classList.add("visible"); scrollToBottom(); }
function hideTyping() { typingIndicator.classList.remove("visible"); }

// ── Status bar ─────────────────────────────────────────────────────────────────
function setStatus(text) {
    botStatusText.textContent = text;
}

// ── Input lock / unlock ────────────────────────────────────────────────────────
function lockInput(msg) {
    userInput.disabled    = true;
    userInput.placeholder = msg || "Chat ended.";
    sendBtn.disabled      = true;
    voiceBtn.disabled     = true;
}

function unlockInput() {
    chatEnded             = false;
    userInput.disabled    = false;
    userInput.placeholder = "Type how you feel… e.g. 'my head hurts' or 'I have fever'";
    sendBtn.disabled      = true;
    voiceBtn.disabled     = false;
    userInput.focus();
}

// ── End Chat Modal ─────────────────────────────────────────────────────────────
function openEndChatModal() {
    endChatModal.classList.add("open");
}

function closeEndChatModal() {
    endChatModal.classList.remove("open");
    if (!chatEnded) userInput.focus();
}

async function confirmEndChat() {
    closeEndChatModal();
    isProcessing = true;
    sendBtn.disabled = true;
    setStatus("Ending chat…");
    showTyping();

    try {
        const data = await callAPI("yes end chat");
        hideTyping();
        setStatus("AI Medical Assistant • Online");
        appendBotMessage(data);
    } catch {
        hideTyping();
        setStatus("AI Medical Assistant • Online");
        appendBotMessage({
            response: "**Thank you for using MediBot! 💙**\n\nStay healthy and take care. Click **New Chat** to start a new consultation anytime.",
            type: "end_chat",
            suggestions: [],
            timestamp: now()
        });
    } finally {
        isProcessing = false;
        chatEnded = true;
        lockInput("Chat ended. Click 'New Chat' to start again.");
    }
}

// ── About Modal ────────────────────────────────────────────────────────────────
function openAboutModal()  { aboutModal.classList.add("open"); }
function closeAboutModal() { aboutModal.classList.remove("open"); }

// ── New Chat ───────────────────────────────────────────────────────────────────
async function doNewChat() {
    try { await fetch("/api/reset", { method: "POST" }); } catch (_) {}

    // Remove all messages except the welcome message
    chatContainer.querySelectorAll(".message:not(#welcomeMessage)").forEach(m => m.remove());

    unlockInput();
    setStatus("AI Medical Assistant • Online");
    showToast("New consultation started! 🩺");
}

// ── Sidebar ────────────────────────────────────────────────────────────────────
function isDesktop() { return window.innerWidth > 900; }

function toggleSidebar() {
    if (isDesktop()) {
        sidebar.classList.toggle("desktop-hidden");
        overlay.classList.remove("visible");
    } else {
        sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
    }
}

function openSidebar() {
    if (isDesktop()) {
        sidebar.classList.remove("desktop-hidden");
    } else {
        sidebar.classList.add("open");
        overlay.classList.add("visible");
    }
}

function closeSidebar() {
    if (isDesktop()) {
        // on desktop, X button inside sidebar hides it
        sidebar.classList.add("desktop-hidden");
        overlay.classList.remove("visible");
    } else {
        sidebar.classList.remove("open");
        overlay.classList.remove("visible");
    }
}

// ── Utilities ──────────────────────────────────────────────────────────────────
function el(tag, className) {
    const e = document.createElement(tag);
    if (className) e.className = className;
    return e;
}

function scrollToBottom() {
    requestAnimationFrame(() => { chatContainer.scrollTop = chatContainer.scrollHeight; });
}

function autoResizeTextarea() {
    userInput.style.height = "auto";
    userInput.style.height = Math.min(userInput.scrollHeight, 120) + "px";
}

function updateCharCount() {
    const n = userInput.value.length;
    charCount.textContent = `${n}/500`;
    charCount.style.color = n > 450 ? "var(--danger)" : n > 400 ? "var(--warning)" : "var(--text-muted)";
}

function now() {
    return new Date().toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" });
}

let _toastTimer = null;
function showToast(msg, duration = 3000) {
    toast.textContent = msg;
    toast.classList.add("show");
    clearTimeout(_toastTimer);
    _toastTimer = setTimeout(() => toast.classList.remove("show"), duration);
}

// ── Global: called from inline onclick on welcome feature cards ────────────────
function sendQuickMessage(message) {
    sendMessage(message);
}
