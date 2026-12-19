
import random
import json
import os
import html
import telebot
from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)
from config import BOT_TOKEN

WEB_APP_URL = "https://dmitrohudnak-prog.github.io/4A-Games/miniapp/index.html"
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

DEFAULT_REPLIES = [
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

QUESTS = [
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
    "/inventory — перевірити спорядження у наплічнику\n"
    "/gift [ім'я] — передати талісман іншому мандрівнику\n"
    "/riddle — отримати загадку провідника\n"
    "/dice — кинути кубик долі\n"
    "/app — відкрити міні-додаток\n\n"
    "Також ти можеш користуватися кнопками внизу або просто писати мені про свій настрій."
)

RIDDLES = [
    "Загадка: Я маю міста, але не маю будинків; маю гори, але не маю дерев; маю воду, але не маю риби. Що я?",
    "Загадка: Я завжди показую шлях, хоча сам нікуди не ходжу. Без мене мандрівник легко заблукає, але я боюся великого шматка заліза. Що я?",
    "Загадка: Чим більше ти їх робиш під час подорожі, тим більше залишаєш їх позаду себе. Що це?",
    "Загадка: Я не маю ніг, але можу перенести тебе через океани та пустелі, не залишаючи затишного крісла. Хто я?",
    "Загадка: Вона буває залізною, водною, повітряною або звивистою лісовою. Вона нікуди не рухається, але саме по ній ми дістаємося до найвіддаленіших куточків світу. Що це?",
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


def save_inventories():
    temporary_file = INVENTORY_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(inventories, file, ensure_ascii=False, indent=4)

    os.replace(temporary_file, INVENTORY_FILE)


def get_user_inventory(user_id):
    return inventories.get(str(user_id), [])


def guide_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(KeyboardButton(ADVICE_BUTTON), KeyboardButton(DIRECTION_BUTTON))
    markup.add(KeyboardButton(MINI_APP_BUTTON, web_app=WebAppInfo(url=WEB_APP_URL)))
    return markup


def send_guide_reply(chat_id, replies):
    reply = random.choice(replies)
    bot.send_message(chat_id, reply, reply_markup=guide_menu())


def get_mood_reply(text_lowered):
    for mood, reply in MOOD_REPLIES.items():
        if mood in text_lowered:
            return reply
    return None


@bot.message_handler(commands=["start"])
def handle_start(message):
    user_name = message.from_user.first_name or "мандрівнику"

    bot.send_message(
        message.chat.id,
        START_TEXT.format(name=user_name),
        reply_markup=guide_menu(),
    )


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(
        message.chat.id,
        HELP_TEXT,
        reply_markup=guide_menu(),
    )


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    quest = random.choice(QUESTS)

    bot.send_message(
        message.chat.id,
        f"🧭 Твоє завдання на сьогодні:\n{quest}",
        reply_markup=guide_menu(),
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
            reply_markup=guide_menu(),
        )
        return

    items_formatted = "\n".join(
        f"🎒 {html.escape(item)}" for item in items
    )

    bot.send_message(
        message.chat.id,
        f"🎒 Твій наплічник:\n\n{items_formatted}\n\n"
        f"📦 Усього предметів: {len(items)}",
        reply_markup=guide_menu(),
        parse_mode="HTML",
    )


@bot.message_handler(commands=["gift"])
def handle_gift(message):
    parts = message.text.split(maxsplit=1)

    if len(parts) > 1:
        recipient = html.escape(parts[1])

        bot.send_message(
            message.chat.id,
            f"🎁 Провідник передає магічний сувенір для {recipient}!",
            reply_markup=guide_menu(),
            parse_mode="HTML",
        )
    else:
        bot.send_message(
            message.chat.id,
            "Вкажи ім'я мандрівника після команди. Наприклад: /gift Олена",
            reply_markup=guide_menu(),
        )


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    riddle = random.choice(RIDDLES)

    bot.send_message(
        message.chat.id,
        riddle,
        reply_markup=guide_menu(),
    )


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    dice = random.randint(1, 6)

    bot.send_message(
        message.chat.id,
        f"🎲 Кубик долі показав: {dice}! Твоя удача зростає.",
        reply_markup=guide_menu(),
    )


@bot.message_handler(commands=["app"])
def handle_app(message):
    markup = InlineKeyboardMarkup()

    markup.add(
        InlineKeyboardButton(
            text="Відкрити міні-додаток",
            web_app=WebAppInfo(url=WEB_APP_URL),
        )
    )

    bot.send_message(
        message.chat.id,
        "🗺️ Натисни кнопку нижче, щоб відкрити міні-додаток провідника:",
        reply_markup=markup,
    )

@bot.message_handler(content_types=["web_app_data"], func=lambda message: True)
def handle_web_app_data(message):
    try:
        print("ОТРИМАНО WEB_APP_DATA:", message.web_app_data.data)
        payload = json.loads(message.web_app_data.data)

        if not isinstance(payload, dict):
            raise ValueError("Некоректний формат даних")

        if payload.get("type") != "inventory":
            return

        items = payload.get("items", [])

        if not isinstance(items, list):
            raise ValueError("Список предметів має бути масивом")

        clean_items = []

        for item in items:
            if isinstance(item, str):
                item = item.strip()

                if item and len(item) <= 200:
                    clean_items.append(item)

        clean_items = clean_items[:100]

        user_id = str(message.from_user.id)

        inventories[user_id] = clean_items
        save_inventories()

        if clean_items:
            formatted = "\n".join(
                f"🎒 {html.escape(item)}" for item in clean_items
            )

            bot.send_message(
                message.chat.id,
                f"✅ Наплічник успішно оновлено!\n\n"
                f"{formatted}\n\n"
                f"📦 Усього предметів: {len(clean_items)}",
                reply_markup=guide_menu(),
                parse_mode="HTML",
            )
        else:
            bot.send_message(
                message.chat.id,
                "✅ Наплічник оновлено. Зараз він порожній.",
                reply_markup=guide_menu(),
            )

    except (json.JSONDecodeError, TypeError, ValueError, OSError):
        bot.send_message(
            message.chat.id,
            "❌ Не вдалося отримати або зберегти наплічник. Спробуй ще раз.",
            reply_markup=guide_menu(),
        )


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    chat_id = message.chat.id
    text = (message.text or "").strip()
    lowered = text.lower()
    user_name = message.from_user.first_name or "мандрівнику"

    if lowered in ("артефакт", "квест2026", "пароль"):
        bot.send_message(
            chat_id,
            "✨ Ти вимовив таємне слово! Туман розступається, "
            "відкриваючи приховану стежку стародавніх мандрівників...",
            reply_markup=guide_menu(),
        )
        return

    if text == ADVICE_BUTTON:
        send_guide_reply(chat_id, ADVICE_REPLIES)
        return

    if text == DIRECTION_BUTTON:
        send_guide_reply(chat_id, DIRECTION_REPLIES)
        return

    mood_answer = get_mood_reply(lowered)

    if mood_answer:
        bot.send_message(
            chat_id,
            mood_answer,
            reply_markup=guide_menu(),
        )
        return

    default_text = random.choice(DEFAULT_REPLIES).format(name=user_name)

    bot.send_message(
        chat_id,
        default_text,
        reply_markup=guide_menu(),
    )


if __name__ == "__main__":
    print("Бот успішно запущений і слухає повідомлення...")
    bot.infinity_polling(skip_pending=True)
