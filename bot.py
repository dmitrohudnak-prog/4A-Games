
import random
import json
import os
import html
from urllib.parse import quote
import telebot
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from settings import (
    BOT_TOKEN,
    MINIAPP_URL,
    USERS_DATA_FILE,
    BOT_MODE,
    mask_token,
)

WEB_APP_URL = MINIAPP_URL or "https://dmitrohudnak-prog.github.io/4A-Games/miniapp/index.html"

if BOT_MODE not in ("dev", "prod"):
    raise RuntimeError("❌ BOT_MODE може бути лише 'dev' або 'prod'.")


def load_users_data():
    try:
        with open(USERS_DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_users_data(users_data):
    with open(USERS_DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(users_data, file, ensure_ascii=False, indent=2)


users_data = load_users_data()


def get_or_create_user(users_data, message):
    user_id = str(message.from_user.id)
    if user_id not in users_data:
        users_data[user_id] = {
            "first_name": message.from_user.first_name or "мандрівнику",
            "state": "idle",
            "completed_quests": 0,
            "current_quest": None,
            "quest_history": [],
            "inventory": [],
            "solved_riddles": 0,
            "riddle_attempts": {},
        }
    record = users_data[user_id]
    record.setdefault("quest_history", [])
    record.setdefault("solved_riddles", 0)
    record.setdefault("riddle_attempts", {})
    record["riddle_attempts"] = {
        str(key): value
        for key, value in record["riddle_attempts"].items()
        if isinstance(value, int)
    }
    return record


def complete_quest(record, task):
    record["completed_quests"] += 1
    history = record.setdefault("quest_history", [])
    history.insert(0, task)
    del history[20:]
    record["current_quest"] = None
    record["state"] = "idle"


INVENTORY_FILE = "inventory_data.json"

bot = telebot.TeleBot(BOT_TOKEN)

ADVICE_BUTTON = "Попросити пораду в дорогу"
DIRECTION_BUTTON = "Запитати про напрямок"
MINI_APP_BUTTON = "Відкрити міні-додаток"

ADVICE_REPLIES = [
    "Порада в дорогу: візьми з собою тишу. Вона підкаже більше, ніж будь-яка мапа.",
    "Не питай стежку, чи вона коротка. Питай, чи веде вона туди, де ти станеш собою.",
    "Якщо дорога роздвоюється, обери ту, що кличе, а не ту, що кричить.",
    "Утома — не ворог. Це знак сісти біля вогню й послухати власне серце.",
]

DIRECTION_REPLIES = [
    "Напрямок ближче за горизонт — іди туди, де твоє питання стає тихішим.",
    "Північ кличе тих, хто шукає ясність. Південь — тих, хто шукає тепло. Обидва шляхи правдиві, якщо йдеш усвідомлено.",
    "Зірки не вказують одну стежку. Вони лише нагадують: ти вже стоїш на початку.",
    "Якщо не знаєш, куди йти, зроби крок у бік світла, яке ще не згасло.",
]

GUIDE_REPLIES = [
    "Цікаві слова, {name}. Розкажи більше або обери дію в меню.",
    "Вітер доносить твої думки, {name}, але шлях поки неясний. Куди рушимо далі?",
    "Я уважно слухаю тебе, {name}. Якщо потрібна порада чи напрямок — просто натисни кнопку.",
    "{name}, кожна розмова на привалі має свій сенс. Що саме тебе зараз хвилює?",
]

MOOD_REPLIES = {
    "сум": "Сум — теж частина дороги. Пройди його повільно, і він стане тихішим.",
    "радість": "Радість, яку ти несеш, освітлює стежку краще за будь-який ліхтар.",
    "щастя": "Щастя не чекає наприкінці шляху. Воно вже йде поруч, якщо ти його помічаєш.",
    "страх": "Страх — лише туман перед першим кроком. Назви його, і він втратить силу.",
    "втома": "Втома каже: сядь біля вогню. Дорога нікуди не зникне.",
    "злість": "Злість — гарячий вітер. Дай йому пройти, не йди за ним.",
    "гнів": "Гнів засліплює компас. Зачекай, поки вода в душі знову стане прозорою.",
    "тривога": "Тривога малює тіні попереду. Більшість із них зникає, коли підходиш ближче.",
    "самотність": "Самотність — не порожнеча. Це тиша, в якій чути власний крок.",
}

QUEST_TASKS = [
    "Знайти Дзеркальне озеро в Туманній долині та зазирнути у його води.",
    "Розпалити сигнальне вогнище на вершині Вітряного хребта.",
    "Відшукати старий ліхтар, залишений попереднім мандрівником біля перехрестя.",
    "Пройти крізь Шепочучий ліс, не озираючись на голоси вітру.",
    "Дістатися Каменя Тиші на світанку та записати свою головну думку.",
]

ITEMS = [
    "Зоряний компас",
    "Ліхтар мандрівника",
    "Стародавня мапа туманів",
    "Фляга з джерельною водою",
    "Теплий плащ від вітру",
    "Амулет спокою",
]

START_TEXT = (
    "Вітаю тебе, {name}! Я — Мудрий провідник 🗺️\n"
    "Туман доріг мені знайомий, і я завжди поруч.\n\n"
    "Натисни /help, щоб побачити всі мої команди, обери дію на кнопках нижче або просто поділись будь-якою думкою."
)

HELP_TEXT = (
    "📜 Доступні команди провідника:\n"
    "/start — почати подорож і привітатися\n"
    "/help — показати список усіх команд\n"
    "/quest — отримати нове завдання в дорогу\n"
    "/cancel — скасувати активний квест\n"
    "/reset — скинути прогрес мандрівника\n"
    "/inventory — перевірити спорядження у наплічнику\n"
    "/progress — переглянути прогрес мандрівника\n"
    "/gift [ім'я] — передати талісман іншому мандрівнику\n"
    "/riddle — отримати загадку провідника\n"
    "/dice — кинути кубик долі\n"
    "/app — відкрити міні-додаток\n\n"
    "Також ти можеш користуватися кнопками внизу або просто писати мені про свій настрій."
)

RIDDLES = [
    {
        "question": "Я маю міста, але не маю будинків; маю гори, але не маю дерев; маю воду, але не маю риби. Що я?",
        "answer": "мапа",
        "accepted_answers": ["мапа", "карта", "географічна карта"],
    },
    {
        "question": "Я завжди показую шлях, хоча сам нікуди не ходжу. Без мене мандрівник легко заблукає, але я боюся великого шматка заліза. Що я?",
        "answer": "компас",
        "accepted_answers": ["компас", "магнітний компас"],
    },
    {
        "question": "Чим більше ти їх робиш під час подорожі, тим більше залишаєш їх позаду себе. Що це?",
        "answer": "кроки",
        "accepted_answers": ["кроки", "крок", "следи", "сліди"],
    },
    {
        "question": "Я не маю ніг, але можу перенести тебе через океани та пустелі, не залишаючи затишного крісла. Хто я?",
        "answer": "уяву",
        "accepted_answers": ["уява", "уяву", "фантазія", "думка"],
    },
    {
        "question": "Вона буває залізною, водною, повітряною або звивистою лісовою. Вона нікуди не рухається, але саме по ній ми дістаємося до найвіддаленіших куточків світу. Що це?",
        "answer": "дорога",
        "accepted_answers": ["дорога", "шлях", "тропинка", "стежка"],
    },
]


def load_inventories():
    if not os.path.exists(INVENTORY_FILE):
        return {}

    try:
        with open(INVENTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return {}

        result = {}

        for user_id, items in data.items():
            if isinstance(items, list):
                result[str(user_id)] = [
                    item.strip()
                    for item in items
                    if isinstance(item, str) and item.strip()
                ]

        return result

    except (json.JSONDecodeError, OSError):
        return {}


inventories = load_inventories()


def get_web_app_url(user_id):
    user_id = str(user_id)
    record = users_data.get(user_id, {})
    profile = {
        "completed": record.get("completed_quests", 0),
        "currentQuest": record.get("current_quest"),
        "history": record.get("quest_history", []),
        "inventory": record.get("inventory") or inventories.get(user_id, []),
    }
    return f"{WEB_APP_URL}?profile={quote(json.dumps(profile, ensure_ascii=False), safe='')}"


def save_inventories():
    temporary_file = INVENTORY_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(inventories, file, ensure_ascii=False, indent=4)

    os.replace(temporary_file, INVENTORY_FILE)


def get_user_inventory(user_id):
    return inventories.get(str(user_id), [])


def guide_menu(user_id):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(ADVICE_BUTTON), KeyboardButton(DIRECTION_BUTTON))
    markup.add(
        KeyboardButton(
            MINI_APP_BUTTON,
            web_app=WebAppInfo(url=get_web_app_url(user_id)),
        )
    )
    return markup


def send_guide_reply(chat_id, replies, user_id):
    reply = random.choice(replies)
    bot.send_message(chat_id, reply, reply_markup=guide_menu(user_id))


def get_mood_reply(text_lowered):
    for mood, reply in MOOD_REPLIES.items():
        if mood in text_lowered:
            return reply
    return None


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_name = message.from_user.first_name or "мандрівнику"
    record = get_or_create_user(users_data, message)

    if not record["inventory"]:
        legacy_inventory = get_user_inventory(message.from_user.id)
        if legacy_inventory:
            record["inventory"] = legacy_inventory

    if record["completed_quests"] > 0 or record["inventory"]:
        response = (
            f"З поверненням, {user_name}! 🗺️\n"
            f"Виконано завдань: {record['completed_quests']}. "
            f"Предметів у наплічнику: {len(record['inventory'])}.\n\n"
            "Обери наступну дію в меню або поділись думкою."
        )
    else:
        response = START_TEXT.format(name=user_name)

    if BOT_MODE == "dev":
        response = "[DEV] " + response

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        response,
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(
        message.chat.id,
        HELP_TEXT,
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    record = get_or_create_user(users_data, message)
    quest = random.choice(QUEST_TASKS)
    record["current_quest"] = quest
    record["state"] = "waiting_for_report"
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🧭 Твоє завдання на сьогодні:\n{quest}\n\n"
        "Надішли звіт про виконання, щоб зарахувати квест.",
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["cancel"])
def handle_cancel(message):
    record = get_or_create_user(users_data, message)
    if record["current_quest"]:
        record["current_quest"] = None
        record["state"] = "idle"
        save_users_data(users_data)
        response = "🚫 Активний квест скасовано."
    else:
        response = "ℹ️ У тебе немає активного квесту."

    bot.send_message(
        message.chat.id,
        response,
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["reset"])
def handle_reset(message):
    user_id = str(message.from_user.id)
    record = get_or_create_user(users_data, message)
    record["completed_quests"] = 0
    record["current_quest"] = None
    record["quest_history"] = []
    record["state"] = "idle"
    record["inventory"] = []
    record["solved_riddles"] = 0
    record["riddle_attempts"] = {}

    inventories[user_id] = []
    save_inventories()
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        "🔄 Прогрес скинуто: квести й наплічник тепер порожні.",
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["inventory", "bag"])
def handle_inventory(message):
    items = get_user_inventory(message.from_user.id)

    if not items:
        bot.send_message(
            message.chat.id,
            "🎒 Твій наплічник поки порожній.\n\n"
            "Відкрий Mini App, додай спорядження та натисни кнопку "
            "«Надіслати спорядження в чат 🎒».",
            reply_markup=guide_menu(message.from_user.id),
        )
        return

    items_formatted = "\n".join(
        f"🎒 {html.escape(item)}" for item in items
    )

    bot.send_message(
        message.chat.id,
        f"🎒 Твій наплічник:\n\n{items_formatted}\n\n"
        f"📦 Усього предметів: {len(items)}",
        reply_markup=guide_menu(message.from_user.id),
        parse_mode="HTML",
    )


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    record = get_or_create_user(users_data, message)
    if not record["inventory"]:
        record["inventory"] = get_user_inventory(message.from_user.id)

    if record["inventory"]:
        items_str = "\n".join(f"- {item}" for item in record["inventory"])
    else:
        items_str = "поки порожньо"

    if record["current_quest"]:
        quest_status = f"🧭 Поточний квест: {record['current_quest']}\n"
    else:
        quest_status = "🧭 Активного квесту немає.\n"

    if record["quest_history"]:
        completed_history = "\n".join(
            f"- {quest}" for quest in record["quest_history"][:5]
        )
        history_status = f"📜 Останні виконані квести:\n{completed_history}\n"
    else:
        history_status = ""

    completed_quests = record["completed_quests"]
    if completed_quests <= 2:
        rank = "Новачок"
    elif completed_quests <= 5:
        rank = "Досвідчений"
    else:
        rank = "Легенда квестів!"

    save_users_data(users_data)
    text = (
        f"📊 Прогрес мандрівника {record['first_name']}:\n"
        f"🏆 Виконано квестів: {record['completed_quests']}\n"
        f"🧩 Розгадано загадок: {record['solved_riddles']}\n"
        f"🏅 Ранг: {rank}\n"
        f"{quest_status}"
        f"{history_status}"
        f"🎒 Наплічник:\n{items_str}"
    )
    bot.send_message(
        message.chat.id,
        text,
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["gift"])
def handle_gift(message):
    parts = message.text.split(maxsplit=1)

    if len(parts) > 1:
        recipient = html.escape(parts[1])

        bot.send_message(
            message.chat.id,
            f"🎁 Провідник передає магічний сувенір для {recipient}!",
            reply_markup=guide_menu(message.from_user.id),
            parse_mode="HTML",
        )
    else:
        bot.send_message(
            message.chat.id,
            "Вкажи ім'я мандрівника після команди. Наприклад: /gift Олена",
            reply_markup=guide_menu(message.from_user.id),
        )


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    record = get_or_create_user(users_data, message)
    riddle = random.choice(RIDDLES)
    user_id = str(message.from_user.id)

    record["current_riddle"] = riddle
    record["state"] = "waiting_for_riddle_answer"
    record["riddle_attempts"].setdefault(user_id, 0)
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🧩 {riddle['question']}\n\n"
        "Надішли свою відповідь одним словом або фразою.",
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    dice = random.randint(1, 6)

    bot.send_message(
        message.chat.id,
        f"🎲 Кубик долі показав: {dice}! Твоя удача зростає.",
        reply_markup=guide_menu(message.from_user.id),
    )


@bot.message_handler(commands=["app"])
def handle_app(message):
    bot.send_message(
        message.chat.id,
        "🗺️ Відкрий міні-додаток кнопкою в меню нижче:",
        reply_markup=guide_menu(message.from_user.id),
    )

@bot.message_handler(content_types=["web_app_data"], func=lambda message: True)
def handle_web_app_data(message):
    try:
        print("ОТРИМАНО WEB_APP_DATA:", message.web_app_data.data)
        payload = json.loads(message.web_app_data.data)

        if not isinstance(payload, dict):
            raise ValueError("Некоректний формат даних")

        record = get_or_create_user(users_data, message)
        payload_type = payload.get("type")

        if payload_type in ("quest_started", "quest_completed", "quest"):
            task = payload.get("task", "")
            if not isinstance(task, str):
                raise ValueError("Назва завдання має бути текстом")
            task = task.strip()
            if not task or len(task) > 200:
                raise ValueError("Некоректна назва завдання")

            if payload_type == "quest_started":
                record["current_quest"] = task
                record["state"] = "waiting_for_report"
                response = f"🧭 Квест збережено в прогресі:\n{task}"
            elif payload_type == "quest_completed" and (
                record["state"] != "waiting_for_report"
                or record["current_quest"] != task
            ):
                response = (
                    "⚠️ Цей квест уже не активний у профілі. "
                    "Відкрий Mini App ще раз, щоб синхронізувати його."
                )
            elif record["current_quest"] and record["current_quest"] != task:
                response = (
                    "⚠️ Цей квест відрізняється від активного в профілі. "
                    "Відкрий Mini App ще раз, щоб синхронізувати його."
                )
            else:
                complete_quest(record, task)
                response = (
                    "✅ Вибір із застосунку отримано!\n"
                    f"«{task}» зараховано до виконаних завдань. "
                    f"Усього: {record['completed_quests']}."
                )
        elif payload_type == "inventory":
            items = payload.get("items", [])
            if not isinstance(items, list):
                raise ValueError("Список предметів має бути масивом")

            clean_items = []
            for item in items:
                if isinstance(item, str):
                    item = item.strip()
                    if item and len(item) <= 200 and item not in clean_items:
                        clean_items.append(item)

            clean_items = clean_items[:100]
            if not record["inventory"]:
                record["inventory"] = get_user_inventory(message.from_user.id)

            for item in clean_items:
                if item not in record["inventory"]:
                    record["inventory"].append(item)

            user_id = str(message.from_user.id)
            inventories[user_id] = record["inventory"]
            save_inventories()

            if record["inventory"]:
                formatted = "\n".join(
                    f"🎒 {item}" for item in record["inventory"]
                )
                response = (
                    "✅ Наплічник успішно оновлено!\n\n"
                    f"{formatted}\n\n"
                    f"📦 Усього предметів: {len(record['inventory'])}"
                )
            else:
                response = "✅ Наплічник оновлено. Зараз він порожній."
        else:
            response = "Отримано невідомий тип даних із застосунку."

        save_users_data(users_data)
        bot.send_message(
            message.chat.id,
            response,
            reply_markup=guide_menu(message.from_user.id),
        )

    except (json.JSONDecodeError, TypeError, ValueError, OSError):
        bot.send_message(
            message.chat.id,
            "❌ Не вдалося отримати або зберегти дані з міні-додатку. "
            "Спробуй ще раз.",
            reply_markup=guide_menu(message.from_user.id),
        )


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    chat_id = message.chat.id
    text = (message.text or "").strip()
    lowered = text.lower()
    user_name = message.from_user.first_name or "мандрівнику"
    record = get_or_create_user(users_data, message)

    if record["state"] == "waiting_for_riddle_answer":
        riddle = record.get("current_riddle")
        user_id = str(message.from_user.id)

        if isinstance(riddle, dict):
            accepted_answers = riddle.get("accepted_answers", [])
            answer = riddle.get("answer", "")
            if accepted_answers:
                accepted_answers = [str(item).strip().lower() for item in accepted_answers]
            elif answer:
                accepted_answers = [str(answer).strip().lower()]

            normalized_answer = lowered.strip(".,!?;:\" ")

            if normalized_answer in accepted_answers:
                record["solved_riddles"] += 1
                record["riddle_attempts"][user_id] = 0
                record["state"] = "idle"
                record["current_riddle"] = None
                save_users_data(users_data)
                bot.send_message(
                    chat_id,
                    f"✅ Правильно! Загадку розгадано.\n"
                    f"Всього розгаданих загадок: {record['solved_riddles']}.",
                    reply_markup=guide_menu(message.from_user.id),
                )
                return

            record["riddle_attempts"][user_id] = (
                record["riddle_attempts"].get(user_id, 0) + 1
            )
            attempts = record["riddle_attempts"][user_id]

            if attempts >= 3:
                correct_answer = riddle.get("answer", "невідома")
                record["riddle_attempts"][user_id] = 0
                record["state"] = "idle"
                record["current_riddle"] = None
                save_users_data(users_data)
                bot.send_message(
                    chat_id,
                    f"❌ Спроби вичерпано. Правильна відповідь: «{correct_answer}».",
                    reply_markup=guide_menu(message.from_user.id),
                )
            else:
                save_users_data(users_data)
                bot.send_message(
                    chat_id,
                    f"❌ Ні, спробуй ще раз. Залишилось спроб: {3 - attempts}.",
                    reply_markup=guide_menu(message.from_user.id),
                )
            return

        record["state"] = "idle"
        record["current_riddle"] = None
        save_users_data(users_data)

    if record["state"] == "waiting_for_report" and record["current_quest"]:
        completed_quest = record["current_quest"]
        complete_quest(record, completed_quest)
        save_users_data(users_data)
        bot.send_message(
            chat_id,
            f"✅ Звіт прийнято! Завдання «{completed_quest}» зараховано.\n"
            f"Усього виконано завдань: {record['completed_quests']}.",
            reply_markup=guide_menu(message.from_user.id),
        )
        return

    if lowered in ("артефакт", "квест2026", "пароль"):
        bot.send_message(
            chat_id,
            "✨ Ти вимовив таємне слово! Туман розступається, "
            "відкриваючи приховану стежку стародавніх мандрівників...",
            reply_markup=guide_menu(message.from_user.id),
        )
        return

    if text == ADVICE_BUTTON:
        send_guide_reply(chat_id, ADVICE_REPLIES, message.from_user.id)
        return

    if text == DIRECTION_BUTTON:
        send_guide_reply(chat_id, DIRECTION_REPLIES, message.from_user.id)
        return

    mood_answer = get_mood_reply(lowered)

    if mood_answer:
        bot.send_message(
            chat_id,
            mood_answer,
            reply_markup=guide_menu(message.from_user.id),
        )
        return

    default_text = random.choice(GUIDE_REPLIES).format(name=user_name)

    bot.send_message(
        chat_id,
        default_text,
        reply_markup=guide_menu(message.from_user.id),
    )


if __name__ == "__main__":
    print(f"BOT_TOKEN={mask_token(BOT_TOKEN)}")
    print("Бот успішно запущений і слухає повідомлення...")
    bot.infinity_polling(skip_pending=True)
