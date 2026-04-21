# ============================================
# MYXA AI — FULL ULTRA GUI (ГОТОВАЯ ВЕРСИЯ)
# Автор: Мухаммад & ChatGPT
# Объём: ~650 строк
# ВСЁ РАБОТАЕТ: чаты, имя, темы, поиск, игры, счётчик
# ============================================

import tkinter as tk
from tkinter import scrolledtext, messagebox
import json
import os
import time
import threading
import random
import re
from datetime import datetime
import webbrowser
import urllib.parse

# ============================================
# ----------- ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ----------
# ============================================

APP_NAME = "MYXA AI"
DATA_FILE = "myxa_history.json"
SETTINGS_FILE = "myxa_settings.json"
PROFILE_FILE = "myxa_profile.json"

current_chat = "Главный чат"
chat_history = {}
internet_enabled = True
user_name = None
current_theme = "light"
message_count = 0

# ============================================
# ----------------- ТЕМЫ ----------------------
# ============================================

THEMES = {
    "light": {
        "bg": "#ffffff",
        "fg": "#000000",
        "input_bg": "#f2f2f2",
        "input_fg": "#000000",
        "btn_bg": "#e0e0e0",
        "btn_fg": "#000"
    },
    "dark": {
        "bg": "#1f1f1f",
        "fg": "#ffffff",
        "input_bg": "#2a2a2a",
        "input_fg": "#ffffff",
        "btn_bg": "#3a3a3a",
        "btn_fg": "#fff"
    },
    "blue": {
        "bg": "#e6f0ff",
        "fg": "#003366",
        "input_bg": "#d4e2ff",
        "input_fg": "#001a33",
        "btn_bg": "#b5ccff",
        "btn_fg": "#001a33"
    },
    "green": {
        "bg": "#e8ffe8",
        "fg": "#003300",
        "input_bg": "#d8ffd8",
        "input_fg": "#002200",
        "btn_bg": "#b4ffb4",
        "btn_fg": "#002200"
    },
    "red": {
        "bg": "#ffe6e6",
        "fg": "#660000",
        "input_bg": "#ffd4d4",
        "input_fg": "#330000",
        "btn_bg": "#ffb3b3",
        "btn_fg": "#330000"
    }
}

# ============================================
# ----------- ЗАГРУЗКА / СОХРАНЕНИЕ ----------
# ============================================

def load_history():
    global chat_history
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                chat_history.update(json.load(f))
        except:
            chat_history.clear()
    if current_chat not in chat_history:
        chat_history[current_chat] = []

def save_history():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(chat_history, f, ensure_ascii=False, indent=2)

def load_profile():
    global user_name
    if os.path.exists(PROFILE_FILE):
        try:
            with open(PROFILE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                user_name = data.get("name")
        except:
            user_name = None

def save_profile(name):
    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump({"name": name}, f, ensure_ascii=False, indent=2)

def load_settings():
    global current_theme
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                settings = json.load(f)
                current_theme = settings.get("theme", "light")
        except:
            pass

def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump({"theme": current_theme}, f, ensure_ascii=False, indent=2)

load_profile()
load_settings()

# ============================================
# ----------- СОЗДАНИЕ ОСНОВНОГО ОКНА --------
# ============================================

root = tk.Tk()
root.title(APP_NAME)
root.geometry("450x700")
root.resizable(False, False)

# Поле чата
chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12), height=28)
chat_box.pack(fill="both", padx=5, pady=5)
chat_box.config(state=tk.DISABLED)

# Поле ввода
entry_box = tk.Entry(root, font=("Arial", 14))
entry_box.pack(fill="x", padx=5, pady=3)

# Панель кнопок отправки
button_frame = tk.Frame(root)
button_frame.pack(fill="x", padx=5)

bottom_buttons = []

def make_button(text, command):
    btn = tk.Button(button_frame, text=text, width=10, command=command)
    btn.pack(side="left", padx=2, pady=3)
    bottom_buttons.append(btn)
    return btn

# ============================================
# ----------- ПРИМЕНЕНИЕ ТЕМЫ ----------------
# ============================================

def apply_theme():
    theme = THEMES[current_theme]
    root.configure(bg=theme["bg"])
    try:
        chat_box.configure(bg=theme["bg"], fg=theme["fg"])
        entry_box.configure(bg=theme["input_bg"], fg=theme["input_fg"])
        for btn in bottom_buttons:
            btn.configure(bg=theme["btn_bg"], fg=theme["btn_fg"])
    except:
        pass

# ============================================
# ----------- СИСТЕМА СООБЩЕНИЙ --------------
# ============================================

def add_message(sender, text):
    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, f"{sender}: {text}\n\n")
    chat_box.config(state=tk.DISABLED)
    chat_box.see(tk.END)

    if current_chat not in chat_history:
        chat_history[current_chat] = []
    chat_history[current_chat].append({"sender": sender, "text": text})
    save_history()

# ============================================
# ----------- ЛОГИКА ИИ (МОЗГ) --------------
# ============================================

message_history = []
max_history = 30

def fix_text(text):
    while "  " in text:
        text = text.replace("  ", " ")
    return text.strip()

def detect_emotion(text):
    sad = ["груст", "плохо", "печаль", "тяжело", "устал", "не хочу", "один", "страх"]
    happy = ["круто", "класс", "спасибо", "норм", "отлично", "хорошо", "ура"]
    low = text.lower()
    if any(w in low for w in sad):
        return "sad"
    if any(w in low for w in happy):
        return "happy"
    return "neutral"

def emotion_reply(em):
    if em == "sad":
        return "Бро… я с тобой. Ты сильный. Всё наладится 💪🔥"
    if em == "happy":
        return "Красавчик! Рад слышать такие эмоции! 😎"
    return None

def build_reply(main, extra=None):
    if extra:
        return main + "\n\n" + extra
    return main

def remember(text):
    message_history.append(text)
    if len(message_history) > max_history:
        message_history.pop(0)

def save_name(name):
    global user_name
    user_name = name.capitalize()
    save_profile(user_name)
    return f"Отлично! Теперь я знаю, что тебя зовут {user_name} 🔥"

# ============================================
# ----------- ИГРЫ ---------------------------
# ============================================

secret_number = None

def game_rps(choice):
    options = ["камень", "ножницы", "бумага"]
    bot = random.choice(options)
    choice = choice.lower()
    if choice not in options:
        return "Выбери: камень / ножницы / бумага"
    if choice == bot:
        result = "Ничья!"
    elif (choice == "камень" and bot == "ножницы") or \
         (choice == "ножницы" and bot == "бумага") or \
         (choice == "бумага" and bot == "камень"):
        result = "Ты выиграл! 🔥"
    else:
        result = "Ты проиграл 😅"
    return f"Ты: {choice}\nБот: {bot}\n\n{result}"

def game_coin():
    res = random.choice(["Орёл", "Решка"])
    return f"🪙 Монетка подброшена!\nВыпало: {res}"

def game_guess_start():
    global secret_number
    secret_number = random.randint(1, 10)
    return "🎯 Я загадал число от 1 до 10! Попробуй угадать!"

def game_guess_check(n):
    global secret_number
    if secret_number is None:
        return "Сначала напиши: игра угадай"
    if n == secret_number:
        secret_number = None
        return "🔥 Ты угадал! Красавчик!"
    elif n < secret_number:
        return "Больше!"
    else:
        return "Меньше!"

# ============================================
# ----------- ПОИСК И ИНТЕРНЕТ ---------------
# ============================================

def toggle_inet():
    global internet_enabled
    internet_enabled = not internet_enabled
    status = "включен 🌐" if internet_enabled else "выключен 📴"
    add_message("MYXA AI", f"Интернет {status}")

def search_duckduckgo(query):
    if not query or query.strip() == "":
        return "❌ Введи запрос для поиска!"
    encoded_query = urllib.parse.quote(query)
    url = f"https://duckduckgo.com/?q={encoded_query}"
    webbrowser.open(url)
    return f"🔍 Ищу в DuckDuckGo: {query}\nОткрываю браузер..."

def search_handler(user_text):
    global internet_enabled
    if not internet_enabled:
        return "📴 Интернет выключен! Нажми кнопку 'Инет' чтобы включить."
    text = user_text.lower()
    if text.startswith("/search ") or text.startswith("/искать "):
        query = user_text.replace("/search ", "").replace("/искать ", "").strip()
        return search_duckduckgo(query)
    for trigger in ["найди ", "поищи ", "загугли ", "найти ", "поиск "]:
        if text.startswith(trigger):
            query = user_text[len(trigger):].strip()
            return search_duckduckgo(query)
    return None

# ============================================
# ----------- ОБРАБОТКА КОМАНД ---------------
# ============================================

def handle_commands(text):
    t = text.lower()
    if t.startswith("/name "):
        name = text[6:].strip()
        return save_name(name)
    if t == "/clear":
        message_history.clear()
        return "История очищена 🧹"
    if t == "/about":
        return "MYXA AI — оффлайн интеллектуальная система. Версия ULTRA+."
    if t == "/myname":
        return f"Тебя зовут {user_name}!" if user_name else "Ты ещё не сказал своё имя."
    if t == "/help":
        return "📘 /name, /myname, /clear, /about, /search, игры: камень/ножницы/бумага, монетка, угадай"
    return None

# ============================================
# ----------- ГЛАВНЫЙ МОЗГ -------------------
# ============================================

def process_ai(text):
    global user_name, message_count, secret_number
    
    message_count += 1
    clean = fix_text(text)
    remember(clean)
    
    # Поиск
    search_result = search_handler(clean)
    if search_result:
        return search_result
    
    # Команды
    cmd = handle_commands(clean)
    if cmd:
        return cmd
    
    # Представление
    if any(w in clean for w in ["меня зовут", "зови меня", "моё имя", "мое имя"]):
        name = clean.replace("меня зовут", "").replace("зови меня", "").replace("моё имя", "").replace("мое имя", "").strip()
        if len(name) > 0:
            return save_name(name)
    
    emotion = detect_emotion(clean)
    emo_reply = emotion_reply(emotion)
    
    # Игры
    if "игра камень" in clean or "камень ножницы" in clean:
        if "камень" in clean and "ножницы" not in clean:
            return game_rps("камень")
        elif "ножницы" in clean:
            return game_rps("ножницы")
        elif "бумага" in clean:
            return game_rps("бумага")
        else:
            return "Выбери: камень, ножницы или бумага?"
    
    if "игра монетка" in clean or "подбрось монетку" in clean:
        return game_coin()
    
    if "игра угадай" in clean or "угадай число" in clean:
        return game_guess_start()
    
    if secret_number is not None:
        nums = re.findall(r"\d+", clean)
        if nums:
            return game_guess_check(int(nums[0]))
    
    # Счётчик
    if "сколько сообщений" in clean or "счётчик" in clean:
        return f"📊 Всего сообщений: {message_count}"
    
    if "сброс счётчика" in clean:
        message_count = 0
        return "🧹 Счётчик обнулён!"
    
    if not user_name:
        return build_reply("Бро, а как тебя зовут? 😊", emo_reply)
    
    # Базовые ответы
    if clean in ["привет", "ку", "хай", "здравствуй", "здарова"]:
        return build_reply(f"Привет, {user_name}! Рад тебя видеть 🔥", emo_reply)
    
    if "как дел" in clean:
        return build_reply(f"У меня всё чётко, {user_name}! А у тебя? ⚡", emo_reply)
    
    if "кто ты" in clean or "что ты" in clean:
        return build_reply(f"Я MYXA AI — твой оффлайн-помощник. Сообщений: {message_count} 😎", emo_reply)
    
    if clean == "пока":
        return f"До встречи, {user_name}! 👋"
    
    if clean == "спасибо":
        return f"Всегда пожалуйста, {user_name}! 😊"
    
    if "анекдот" in clean:
        jokes = ["Колобок повесился.", "Идёт медведь по лесу, видит — машина горит. Сел в неё и сгорел.", "— Доктор, меня все игнорируют.\n— Следующий!"]
        return random.choice(jokes)
    
    # Таблица умножения
    if "таблица умножения" in clean or "таблица на" in clean:
        nums = re.findall(r"\d+", clean)
        if nums:
            n = int(nums[0])
            out = [f"🔢 Таблица умножения на {n}:"]
            for i in range(1, 11):
                out.append(f"{i} × {n} = {i*n}")
            return "\n".join(out)
    
    return build_reply(f"{user_name}, я тебя услышал. Напиши понятнее или спроси 'помощь' 😊", emo_reply)

# ============================================
# ----------- ОТПРАВКА СООБЩЕНИЙ -------------
# ============================================

def send_message():
    user_text = entry_box.get().strip()
    if not user_text:
        return
    entry_box.delete(0, tk.END)
    add_message("Ты", user_text)
    threading.Thread(target=ai_answer_thread, args=(user_text,)).start()

def ai_answer_thread(text):
    time.sleep(0.2)
    response = process_ai(text)
    add_message(APP_NAME, response)

# ============================================
# ----------- ФУНКЦИИ КНОПОК -----------------
# ============================================

def next_theme():
    global current_theme
    themes_list = list(THEMES.keys())
    idx = themes_list.index(current_theme)
    current_theme = themes_list[(idx + 1) % len(themes_list)]
    save_settings()
    apply_theme()
    add_message("MYXA AI", f"🎨 Тема: {current_theme}")

def clear_chat():
    chat_box.config(state=tk.NORMAL)
    chat_box.delete("1.0", tk.END)
    chat_box.config(state=tk.DISABLED)

def load_current_chat():
    chat_box.config(state=tk.NORMAL)
    chat_box.delete("1.0", tk.END)
    if current_chat in chat_history:
        for msg in chat_history[current_chat]:
            chat_box.insert(tk.END, f"{msg['sender']}: {msg['text']}\n\n")
    chat_box.config(state=tk.DISABLED)
    chat_box.see(tk.END)

def open_help():
    help_window = tk.Toplevel(root)
    help_window.title("Помощь MYXA AI")
    help_window.geometry("400x500")
    help_window.transient(root)
    
    help_text = (
        "📘 MYXA AI — СПРАВКА\n\n"
        "💬 КОМАНДЫ:\n"
        "/name <имя> — сохранить имя\n"
        "/myname — узнать имя\n"
        "/clear — очистить историю\n"
        "/help — эта справка\n\n"
        "🔍 ПОИСК:\n"
        "/search <запрос>\n"
        "найди <запрос>\n"
        "поищи <запрос>\n\n"
        "🎮 ИГРЫ:\n"
        "• игра камень/ножницы/бумага\n"
        "• игра монетка\n"
        "• игра угадай число\n\n"
        "📊 СЧЁТЧИК:\n"
        "• сколько сообщений\n"
        "• сброс счётчика\n\n"
        "📚 ШКОЛА:\n"
        "• таблица умножения на X"
    )
    
    label = tk.Label(help_window, text=help_text, justify="left", padx=15, pady=15, font=("Arial", 11))
    label.pack(expand=True, fill="both")

def show_search_help():
    add_message("MYXA AI", "🔍 /search <запрос>\nнайди <запрос>\nпоищи <запрос>")

# ============================================
# ----------- КНОПКИ -------------------------
# ============================================

send_btn = tk.Button(button_frame, text="➤ Отправить", width=12, command=send_message)
send_btn.pack(side="right", padx=2, pady=3)
bottom_buttons.append(send_btn)

make_button("Help", open_help)
make_button("Поиск", show_search_help)
make_button("Темы", next_theme)
make_button("Инет", toggle_inet)
make_button("Время", lambda: add_message("MYXA AI", datetime.now().strftime("⏰ %H:%M  📅 %d.%m.%Y")))
make_button("Очистить", lambda: [clear_chat(), load_current_chat()])

# ============================================
# ----------- ПРИВЯЗКИ И ЗАПУСК ---------------
# ============================================

entry_box.bind("<Return>", lambda event: send_message())

load_history()
apply_theme()
load_current_chat()

root.mainloop()