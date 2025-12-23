import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from datetime import datetime
import random
import json
import os

TOKEN = "8463332541:AAGNUfFfhGfBpDKN8DzQYF1DCz5TYtD0azg"

bot = telebot.TeleBot(TOKEN)

DATA_FILE = "bot_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {'tasks': {}, 'notes': {}, 'goals': {}, 'habits': {}, 'user_states': {}}

def save_data():
    data = {
        'tasks': {str(k): v for k, v in tasks.items()},
        'notes': {str(k): v for k, v in notes.items()},
        'goals': {str(k): v for k, v in goals.items()},
        'habits': {str(k): v for k, v in habits.items()},
        'user_states': {str(k): v for k, v in user_states.items()}
    }
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)

data = load_data()
tasks = {int(k): v for k, v in data.get('tasks', {}).items()}
notes = {int(k): v for k, v in data.get('notes', {}).items()}
goals = {int(k): v for k, v in data.get('goals', {}).items()}
habits = {int(k): v for k, v in data.get('habits', {}).items()}
user_states = {int(k): v for k, v in data.get('user_states', {}).items()}

motivations = [
    "💪 تو قوی‌تر از چیزی هستی که فکر میکنی!",
    "🌟 هر روز یه قدم کوچیک، تغییر بزرگ میسازه!",
    "🔥 موفقیت عادته، نه اتفاق!",
    "⭐ امروز بهترین روز برای شروعه!",
    "🚀 رویاهات رو دنبال کن!",
    "💎 سخت کار کن، نتیجه میاد!",
    "🎯 تمرکز کن روی هدفت!",
    "🌈 بعد از هر سختی، آسونی هست!",
    "✨ تو لایق بهترین‌هایی!",
    "🏆 شکست، شروع موفقیته!",
    "💫 به خودت ایمان داشته باش!",
    "🌱 رشد کردن زمان میبره، صبور باش!",
    "⚡ انرژیت رو بذار رو چیزای مثبت!",
    "🎉 کارهای کوچیک رو جشن بگیر!",
    "🦋 تغییر از تو شروع میشه!",
    "📈 هر روز ۱٪ بهتر شو!",
    "🌻 مثبت فکر کن، مثبت زندگی کن!",
    "💖 خودت رو دوست داشته باش!",
    "🎯 هدف‌دار زندگی کن!",
    "🔑 کلید موفقیت پشتکاره!"
]

def get_main_keyboard():
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("📝 کارهای روزانه", callback_data="menu_tasks"))
    keyboard.add(InlineKeyboardButton("📓 یادداشت‌ها", callback_data="menu_notes"))
    keyboard.add(InlineKeyboardButton("🎯 اهداف", callback_data="menu_goals"))
    keyboard.add(InlineKeyboardButton("📊 عادت‌ها", callback_data="menu_habits"))
    keyboard.add(InlineKeyboardButton("💫 جمله انگیزشی", callback_data="motivation"))
    return keyboard

def get_tasks_keyboard(user_id):
    keyboard = InlineKeyboardMarkup()
    if user_id in tasks and tasks[user_id]:
        for i, task in enumerate(tasks[user_id]):
            if task['done']:
                text = f"✅ {task['name']}"
            else:
                text = f"⬜ {task['name']}"
            keyboard.add(InlineKeyboardButton(text, callback_data=f"toggle_{i}"), InlineKeyboardButton("🗑", callback_data=f"delete_{i}"))
    keyboard.add(InlineKeyboardButton("➕ اضافه کردن کار", callback_data="add_task"))
    keyboard.add(InlineKeyboardButton("🔄 ریست همه", callback_data="reset_tasks"))
    keyboard.add(InlineKeyboardButton("🗑 حذف همه", callback_data="clear_tasks"))
    keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="back_main"))
    return keyboard

def get_notes_keyboard(user_id):
    keyboard = InlineKeyboardMarkup()
    if user_id in notes and notes[user_id]:
        for i, note in enumerate(notes[user_id]):
            text = f"📄 {note['title'][:20]}"
            keyboard.add(InlineKeyboardButton(text, callback_data=f"view_note_{i}"), InlineKeyboardButton("🗑", callback_data=f"delete_note_{i}"))
    keyboard.add(InlineKeyboardButton("➕ یادداشت جدید", callback_data="add_note"))
    keyboard.add(InlineKeyboardButton("🗑 حذف همه", callback_data="clear_notes"))
    keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="back_main"))
    return keyboard

def get_goals_keyboard(user_id):
    keyboard = InlineKeyboardMarkup()
    if user_id in goals and goals[user_id]:
        for i, goal in enumerate(goals[user_id]):
            progress = int((goal['current'] / goal['target']) * 100) if goal['target'] > 0 else 0
            text = f"🎯 {goal['name']} ({progress}%)"
            keyboard.add(InlineKeyboardButton(text, callback_data=f"view_goal_{i}"), InlineKeyboardButton("➕", callback_data=f"goal_add_{i}"), InlineKeyboardButton("🗑", callback_data=f"delete_goal_{i}"))
    keyboard.add(InlineKeyboardButton("➕ هدف جدید", callback_data="add_goal"))
    keyboard.add(InlineKeyboardButton("🗑 حذف همه", callback_data="clear_goals"))
    keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="back_main"))
    return keyboard

def get_habits_keyboard(user_id):
    keyboard = InlineKeyboardMarkup()
    today = datetime.now().strftime("%Y/%m/%d")
    if user_id in habits and habits[user_id]:
        for i, habit in enumerate(habits[user_id]):
            done_today = today in habit.get('done_dates', [])
            if done_today:
                text = f"✅ {habit['name']} (🔥{habit.get('streak', 0)})"
            else:
                text = f"⬜ {habit['name']} (🔥{habit.get('streak', 0)})"
            keyboard.add(InlineKeyboardButton(text, callback_data=f"toggle_habit_{i}"), InlineKeyboardButton("🗑", callback_data=f"delete_habit_{i}"))
    keyboard.add(InlineKeyboardButton("➕ عادت جدید", callback_data="add_habit"))
    keyboard.add(InlineKeyboardButton("📊 گزارش هفتگی", callback_data="habit_report"))
    keyboard.add(InlineKeyboardButton("🗑 حذف همه", callback_data="clear_habits"))
    keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="back_main"))
    return keyboard

def get_tasks_text(user_id):
    if user_id not in tasks or not tasks[user_id]:
        return "📝 لیست کارهای شما خالیه!\n\nبرای اضافه کردن، دکمه ➕ رو بزن."
    done = sum(1 for t in tasks[user_id] if t['done'])
    total = len(tasks[user_id])
    percent = int((done / total) * 100) if total > 0 else 0
    filled = int(percent / 10)
    bar = "🟩" * filled + "⬜" * (10 - filled)
    return f"📝 کارهای امروز:\n\n{bar} {percent}%\n\n✅ انجام شده: {done}/{total}"

def get_notes_text(user_id):
    if user_id not in notes or not notes[user_id]:
        return "📓 یادداشتی نداری!\n\nبرای اضافه کردن، دکمه ➕ رو بزن."
    total = len(notes[user_id])
    return f"📓 یادداشت‌های شما:\n\n📄 تعداد: {total}\n\n👇 روی هر یادداشت بزن تا ببینی:"

def get_goals_text(user_id):
    if user_id not in goals or not goals[user_id]:
        return "🎯 هدفی نداری!\n\nبرای اضافه کردن، دکمه ➕ رو بزن."
    total = len(goals[user_id])
    completed = sum(1 for g in goals[user_id] if g['current'] >= g['target'])
    return f"🎯 اهداف شما:\n\n📊 تعداد: {total}\n✅ تکمیل شده: {completed}\n\n👇 روی ➕ بزن تا پیشرفت ثبت کنی:"

def get_habits_text(user_id):
    if user_id not in habits or not habits[user_id]:
        return "📊 عادتی نداری!\n\nبرای اضافه کردن، دکمه ➕ رو بزن."
    total = len(habits[user_id])
    today = datetime.now().strftime("%Y/%m/%d")
    done_today = sum(1 for h in habits[user_id] if today in h.get('done_dates', []))
    return f"📊 عادت‌های شما:\n\n📋 تعداد: {total}\n✅ امروز انجام شده: {done_today}/{total}\n\n🔥 = روزهای متوالی"

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    user = message.from_user.first_name
    if user_id not in tasks:
        tasks[user_id] = []
    if user_id not in notes:
        notes[user_id] = []
    if user_id not in goals:
        goals[user_id] = []
    if user_id not in habits:
        habits[user_id] = []
    save_data()
    bot.send_message(message.chat.id, f"سلام {user}! 👋\n\n🏠 منوی اصلی\n\nچی میخوای انجام بدی؟", reply_markup=get_main_keyboard())

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = call.from_user.id
    if user_id not in tasks:
        tasks[user_id] = []
    if user_id not in notes:
        notes[user_id] = []
    if user_id not in goals:
        goals[user_id] = []
    if user_id not in habits:
        habits[user_id] = []
    if call.data == "menu_tasks":
        bot.edit_message_text(get_tasks_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_tasks_keyboard(user_id))
    elif call.data == "menu_notes":
        bot.edit_message_text(get_notes_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_notes_keyboard(user_id))
    elif call.data == "menu_goals":
        bot.edit_message_text(get_goals_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_goals_keyboard(user_id))
    elif call.data == "menu_habits":
        bot.edit_message_text(get_habits_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_habits_keyboard(user_id))
    elif call.data == "motivation":
        quote = random.choice(motivations)
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, quote)
    elif call.data == "back_main":
        bot.edit_message_text("🏠 منوی اصلی\n\nچی میخوای انجام بدی؟", chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_main_keyboard())
    elif call.data == "add_task":
        user_states[user_id] = "adding_task"
        save_data()
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "📝 کار جدید رو بنویس:")
    elif call.data == "reset_tasks":
        for task in tasks[user_id]:
            task['done'] = False
        save_data()
        bot.answer_callback_query(call.id, "🔄 همه تیک‌ها برداشته شد!")
        bot.edit_message_text(get_tasks_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_tasks_keyboard(user_id))
    elif call.data == "clear_tasks":
        tasks[user_id] = []
        save_data()
        bot.answer_callback_query(call.id, "🗑 همه کارها حذف شد!")
        bot.edit_message_text(get_tasks_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_tasks_keyboard(user_id))
    elif call.data.startswith("toggle_") and not call.data.startswith("toggle_habit"):
        index = int(call.data.split("_")[1])
        if index < len(tasks[user_id]):
            tasks[user_id][index]['done'] = not tasks[user_id][index]['done']
            save_data()
            status = "✅" if tasks[user_id][index]['done'] else "⬜"
            bot.answer_callback_query(call.id, status)
            bot.edit_message_text(get_tasks_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_tasks_keyboard(user_id))
    elif call.data.startswith("delete_") and not call.data.startswith("delete_note") and not call.data.startswith("delete_goal") and not call.data.startswith("delete_habit"):
        index = int(call.data.split("_")[1])
        if index < len(tasks[user_id]):
            tasks[user_id].pop(index)
            save_data()
            bot.answer_callback_query(call.id, "🗑")
            bot.edit_message_text(get_tasks_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_tasks_keyboard(user_id))
    elif call.data == "add_note":
        user_states[user_id] = "adding_note_title"
        save_data()
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "📓 موضوع یادداشت رو بنویس:")
    elif call.data == "clear_notes":
        notes[user_id] = []
        save_data()
        bot.answer_callback_query(call.id, "🗑 همه یادداشت‌ها حذف شد!")
        bot.edit_message_text(get_notes_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_notes_keyboard(user_id))
    elif call.data.startswith("view_note_"):
        index = int(call.data.split("_")[2])
        if index < len(notes[user_id]):
            note = notes[user_id][index]
            text = f"📓 {note['title']}\n\n📅 {note['date']}\n\n{note['content']}"
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="menu_notes"))
            bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=keyboard)
    elif call.data.startswith("delete_note_"):
        index = int(call.data.split("_")[2])
        if index < len(notes[user_id]):
            notes[user_id].pop(index)
            save_data()
            bot.answer_callback_query(call.id, "🗑")
            bot.edit_message_text(get_notes_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_notes_keyboard(user_id))
    elif call.data == "add_goal":
        user_states[user_id] = "adding_goal_name"
        save_data()
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "🎯 اسم هدف رو بنویس:\n\nمثال: خوندن کتاب")
    elif call.data == "clear_goals":
        goals[user_id] = []
        save_data()
        bot.answer_callback_query(call.id, "🗑 همه اهداف حذف شد!")
        bot.edit_message_text(get_goals_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_goals_keyboard(user_id))
    elif call.data.startswith("view_goal_"):
        index = int(call.data.split("_")[2])
        if index < len(goals[user_id]):
            goal = goals[user_id][index]
            progress = int((goal['current'] / goal['target']) * 100) if goal['target'] > 0 else 0
            filled = int(progress / 10)
            bar = "🟩" * filled + "⬜" * (10 - filled)
            text = f"🎯 {goal['name']}\n\n{bar} {progress}%\n\n📊 پیشرفت: {goal['current']}/{goal['target']}\n📅 شروع: {goal['date']}"
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("🔙 برگشت", callback_data="menu_goals"))
            bot.edit_message_text(text, chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=keyboard)
    elif call.data.startswith("goal_add_"):
        index = int(call.data.split("_")[2])
        if index < len(goals[user_id]):
            goals[user_id][index]['current'] += 1
            save_data()
            if goals[user_id][index]['current'] >= goals[user_id][index]['target']:
                bot.answer_callback_query(call.id, "🎉 هدف تکمیل شد!")
            else:
                bot.answer_callback_query(call.id, "➕ اضافه شد!")
            bot.edit_message_text(get_goals_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_goals_keyboard(user_id))
    elif call.data.startswith("delete_goal_"):
        index = int(call.data.split("_")[2])
        if index < len(goals[user_id]):
            goals[user_id].pop(index)
            save_data()
            bot.answer_callback_query(call.id, "🗑")
            bot.edit_message_text(get_goals_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_goals_keyboard(user_id))
    elif call.data == "add_habit":
        user_states[user_id] = "adding_habit"
        save_data()
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, "📊 اسم عادت رو بنویس:\n\nمثال: ورزش")
    elif call.data == "clear_habits":
        habits[user_id] = []
        save_data()
        bot.answer_callback_query(call.id, "🗑 همه عادت‌ها حذف شد!")
        bot.edit_message_text(get_habits_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_habits_keyboard(user_id))
    elif call.data.startswith("toggle_habit_"):
        index = int(call.data.split("_")[2])
        if index < len(habits[user_id]):
            today = datetime.now().strftime("%Y/%m/%d")
            if 'done_dates' not in habits[user_id][index]:
                habits[user_id][index]['done_dates'] = []
            if today in habits[user_id][index]['done_dates']:
                habits[user_id][index]['done_dates'].remove(today)
                habits[user_id][index]['streak'] = max(0, habits[user_id][index].get('streak', 0) - 1)
                bot.answer_callback_query(call.id, "⬜ برداشته شد!")
            else:
                habits[user_id][index]['done_dates'].append(today)
                habits[user_id][index]['streak'] = habits[user_id][index].get('streak', 0) + 1
                bot.answer_callback_query(call.id, "✅ آفرین!")
            save_data()
            bot.edit_message_text(get_habits_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_habits_keyboard(user_id))
    elif call.data.startswith("delete_habit_"):
        index = int(call.data.split("_")[2])
        if index < len(habits[user_id]):
            habits[user_id].pop(index)
            save_data()
            bot.answer_callback_query(call.id, "🗑")
            bot.edit_message_text(get_habits_text(user_id), chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=get_habits_keyboard(user_id))
    elif call.data == "habit_report":
        if not habits[user_id]:
            bot.answer_callback_query(call.id, "عادتی نداری!")
            return
        report = "📊 گزارش عادت‌ها:\n\n"
        for habit in habits[user_id]:
            streak = habit.get('streak', 0)
            total = len(habit.get('done_dates', []))
            report += f"🔸 {habit['name']}\n   🔥 متوالی: {streak} روز\n   📅 کل: {total} روز\n\n"
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, report)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    user_id = message.from_user.id
    if user_id not in user_states:
        bot.reply_to(message, "📋 برای شروع:\n/start")
        return
    state = user_states[user_id]
    if state == "adding_task":
        tasks[user_id].append({'name': message.text, 'done': False})
        del user_states[user_id]
        save_data()
        bot.send_message(message.chat.id, f"✅ '{message.text}' اضافه شد!", reply_markup=get_tasks_keyboard(user_id))
    elif state == "adding_note_title":
        user_states[user_id] = {"state": "adding_note_content", "title": message.text}
        save_data()
        bot.send_message(message.chat.id, "📝 حالا متن یادداشت رو بنویس:")
    elif isinstance(state, dict) and state.get("state") == "adding_note_content":
        today = datetime.now().strftime("%Y/%m/%d - %H:%M")
        notes[user_id].append({'title': state['title'], 'content': message.text, 'date': today})
        del user_states[user_id]
        save_data()
        bot.send_message(message.chat.id, f"✅ یادداشت '{state['title']}' ذخیره شد!", reply_markup=get_notes_keyboard(user_id))
    elif state == "adding_goal_name":
        user_states[user_id] = {"state": "adding_goal_target", "name": message.text}
        save_data()
        bot.send_message(message.chat.id, "🔢 هدف عددی رو بنویس:\n\nمثال: 30 (مثلا ۳۰ صفحه)")
    elif isinstance(state, dict) and state.get("state") == "adding_goal_target":
        try:
            target = int(message.text)
            today = datetime.now().strftime("%Y/%m/%d")
            goals[user_id].append({'name': state['name'], 'target': target, 'current': 0, 'date': today})
            del user_states[user_id]
            save_data()
            bot.send_message(message.chat.id, f"✅ هدف '{state['name']}' با هدف {target} اضافه شد!", reply_markup=get_goals_keyboard(user_id))
        except ValueError:
            bot.send_message(message.chat.id, "❌ لطفا یه عدد بنویس!")
    elif state == "adding_habit":
        habits[user_id].append({'name': message.text, 'streak': 0, 'done_dates': []})
        del user_states[user_id]
        save_data()
        bot.send_message(message.chat.id, f"✅ عادت '{message.text}' اضافه شد!", reply_markup=get_habits_keyboard(user_id))

print("ربات روشن شد...")
bot.polling(none_stop=True)
