
const QUEST_TASKS = [
    "Знайти стародавній сувій у закинутій бібліотеці.",
    "Допомогти ковалю відшукати зниклий молот у лісі.",
    "Розгадати загадку вартового біля Північної брами.",
    "Зібрати три світних гриби в темній печері.",
    "Доставити таємний лист алхіміку до заходу сонця.",
    "Знайти загублений амулет біля Срібного водоспаду.",
    "Допомогти мандрівнику знайти дорогу крізь Туманний ліс.",
    "Відшукати старий дзвін на вершині Вітряного пагорба."
];

const INVENTORY_POOL = [
    "🗡️ Сталевий кинджал",
    "🧪 Зілля відновлення здоров'я",
    "🗺️ Стародавня карта скарбів",
    "🕯️ Магічний ліхтар",
    "🔑 Іржавий мідний ключ",
    "🛡️ Дерев'яний щит",
    "🧿 Амулет спокою",
    "🧥 Плащ мандрівника",
    "🧭 Зоряний компас"
];

const ADVICE_REPLIES = [
    "Візьми із собою трохи тиші. Вона іноді підказує більше, ніж будь-яка мапа.",
    "Не поспішай. Навіть найдовша подорож складається з маленьких кроків.",
    "Якщо стежка стала важкою, зроби привал.",
    "Не бійся змінювати маршрут, якщо зрозумів, що шукаєш інше.",
    "Сміливість — це рух попри страх."
];

const DIRECTION_REPLIES = [
    "Північ кличе тих, хто шукає ясність. Південь — тих, хто шукає тепло.",
    "Іди туди, де цікавість сильніша за сумніви.",
    "Коли не знаєш, куди рушити, обери один маленький крок уперед.",
    "Зірки лише нагадують, що вибір за тобою."
];

const MOOD_PHRASES = [
    "Сповнений енергії та готовий підкорювати гори!",
    "Задумливо дивлюся на зоряне небо...",
    "Трохи втомився біля багаття, але вже чекаю на новий похід.",
    "Сьогодні душа просить тиші, спокою та гарячого чаю.",
    "Відчуваю, що попереду на нас чекає велика пригода!"
];

const MOOD_REPLIES = {
    "радість": "Нехай ця радість зігріває тебе й тих, хто поруч!",
    "сум": "Сум — теж частина дороги. Дай собі час.",
    "втома": "Час перепочити. Випий води й дозволь собі відновитися.",
    "тривога": "Зроби повільний вдих і видих. Зосередься на теперішньому.",
    "злість": "Зроби паузу, перш ніж діяти.",
    "самотність": "Напиши другу або поговори з близькою людиною."
};

const STORAGE_KEY = "quest-guide-save-v2";

const tg = window.Telegram?.WebApp;
const $ = id => document.getElementById(id);

let currentInventory = [];
let currentQuest = null;
let saved = loadSave();

function randomItem(items) {
    return items[Math.floor(Math.random() * items.length)];
}

function normalizeSave(data) {
    return {
        completed: Number.isInteger(data.completed) ? data.completed : 0,
        inventory: Array.isArray(data.inventory) ? data.inventory : [],
        history: Array.isArray(data.history) ? data.history : [],
        currentQuest: typeof data.currentQuest === "string" ? data.currentQuest : null
    };
}

function loadSave() {
    const profile = new URLSearchParams(window.location.search).get("profile");

    if (profile) {
        try {
            return normalizeSave(JSON.parse(profile));
        } catch (error) {
            console.error(error);
        }
    }

    try {
        return normalizeSave(JSON.parse(localStorage.getItem(STORAGE_KEY)) || {});
    } catch (error) {
        console.error(error);
        return normalizeSave({});
    }
}

currentQuest = saved.currentQuest;

function save() {
    saved.currentQuest = currentQuest;

    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
    } catch (error) {
        console.error(error);
    }

    updateStats();
}

function updateStats() {
    $("quest-count").textContent = saved.completed;
    $("item-count").textContent = saved.inventory.length;
}

function applyTelegramTheme() {
    if (tg?.themeParams) {
        const theme = tg.themeParams;
        const root = document.documentElement;

        root.style.setProperty(
            "--bg-color",
            theme.bg_color || "#1f1b2e"
        );

        root.style.setProperty(
            "--text-color",
            theme.text_color || "#ffffff"
        );

        root.style.setProperty(
            "--muted-color",
            theme.hint_color || "#b9b2cc"
        );

        root.style.setProperty(
            "--panel-color",
            theme.secondary_bg_color || "#2d2840"
        );

        root.style.setProperty(
            "--accent-color",
            theme.button_color || "#9275ff"
        );

        root.style.setProperty(
            "--input-color",
            theme.bg_color || "#1d1a2a"
        );

        root.style.colorScheme =
            isLightColor(theme.bg_color) ? "light" : "dark";
    }
}

function isLightColor(color) {
    if (!color || !/^#[0-9a-fA-F]{6}$/.test(color)) {
        return false;
    }

    const r = parseInt(color.slice(1, 3), 16);
    const g = parseInt(color.slice(3, 5), 16);
    const b = parseInt(color.slice(5, 7), 16);

    return (r * 299 + g * 587 + b * 114) / 1000 > 155;
}

function updateTimestamp(card) {
    const timestamp = card?.querySelector(".timestamp");

    if (timestamp) {
        timestamp.textContent =
            `Оновлено о ${new Date().toLocaleTimeString()}`;
    }
}

function recordAction(card) {
    updateTimestamp(card);
}

function renderInventory() {
    const list = $("inventory-list");
    list.replaceChildren();

    if (saved.inventory.length === 0) {
        const li = document.createElement("li");
        li.className = "empty";
        li.textContent = "Наплічник поки порожній";
        list.appendChild(li);
        return;
    }

    saved.inventory.forEach((item, index) => {
        const li = document.createElement("li");
        li.className = "inventory-item";

        const name = document.createElement("span");
        name.textContent = item;

        const remove = document.createElement("button");
        remove.className = "remove-item";
        remove.type = "button";
        remove.textContent = "✕";

        remove.addEventListener("click", () => {
            saved.inventory.splice(index, 1);
            currentInventory = [...saved.inventory];

            save();
            renderInventory();

            $("send-status").textContent =
                "Предмет видалено. Наплічник оновлено.";

            updateMainButton();
        });

        li.append(name, remove);
        list.appendChild(li);
    });
}

function renderHistory() {
    const list = $("history-list");
    list.replaceChildren();

    if (saved.history.length === 0) {
        const li = document.createElement("li");
        li.className = "empty";
        li.textContent = "Тут з'являться виконані завдання";
        list.appendChild(li);
        return;
    }

    saved.history.forEach((quest, index) => {
        const li = document.createElement("li");
        li.className = "history-item";

        const name = document.createElement("span");
        name.textContent = quest;

        const number = document.createElement("small");
        number.textContent = `#${saved.history.length - index}`;

        li.append(name, number);
        list.appendChild(li);
    });
}

function updateMainButton() {
    if (!tg) return;

    if (currentInventory.length > 0) {
        tg.MainButton.setText("Надіслати спорядження в чат 🎒");
        tg.MainButton.show();
    } else {
        tg.MainButton.hide();
    }
}

function generateInventory() {
    const shuffled = [...INVENTORY_POOL];

    for (let i = shuffled.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }

    currentInventory = shuffled.slice(0, 3);
    saved.inventory = [...currentInventory];

    save();
    renderInventory();
    updateMainButton();

    $("inventory-hint").textContent =
        "💡 Натискання кнопки внизу збереже твій вибір та поверне тебе до чату.";

    $("send-status").textContent =
        "Знайдено три предмети! Тепер можеш надіслати їх у Telegram.";

    $("inventory-button").textContent = "Знайти ще три предмети";
    updateTimestamp($("inventory-button").closest(".card"));
}

function sendInventory() {
    if (!tg || currentInventory.length === 0) {
        return;
    }

    const payload = {
        type: "inventory",
        items: currentInventory
    };

    tg.sendData(JSON.stringify(payload));
}

$("inventory-button").addEventListener("click", generateInventory);

if (tg) {
    tg.ready();
    tg.expand();

    applyTelegramTheme();

    tg.onEvent("themeChanged", applyTelegramTheme);

    tg.MainButton.onClick(sendInventory);
}

$("quest-button").addEventListener("click", () => {
    currentQuest = randomItem(QUEST_TASKS);

    $("quest-text").textContent = currentQuest;
    $("quest-status").textContent =
        "Завдання синхронізується з ботом. Відкрий застосунок знову, щоб продовжити.";

    $("complete-quest-button").disabled = false;

    save();
    updateTimestamp($("quest-button").closest(".card"));

    if (tg) {
        tg.sendData(JSON.stringify({
            type: "quest_started",
            task: currentQuest
        }));
    }
});

$("complete-quest-button").addEventListener("click", () => {
    if (!currentQuest) return;

    const completedTask = currentQuest;
    saved.completed++;
    saved.history.unshift(completedTask);
    currentQuest = null;

    $("quest-text").textContent =
        "Чудова робота! Нові пригоди вже чекають на тебе.";

    $("quest-status").textContent =
        "Завдання виконано!";

    $("complete-quest-button").disabled = true;

    save();
    renderHistory();
    updateTimestamp($("complete-quest-button").closest(".card"));

    if (tg) {
        tg.sendData(JSON.stringify({
            type: "quest_completed",
            task: completedTask
        }));
    }
});

$("advice-button").addEventListener("click", () => {
    $("advice-text").textContent = randomItem(ADVICE_REPLIES);
    updateTimestamp($("advice-button").closest(".card"));
});

$("direction-button").addEventListener("click", () => {
    $("direction-text").textContent = randomItem(DIRECTION_REPLIES);
    updateTimestamp($("direction-button").closest(".card"));
});

$("mood-button").addEventListener("click", () => {
    $("mood-text").textContent = randomItem(MOOD_PHRASES);
    updateTimestamp($("mood-button").closest(".card"));
});

document.querySelectorAll(".mood-button").forEach(button => {
    button.addEventListener("click", () => {
        document.querySelectorAll(".mood-button").forEach(item => {
            item.classList.remove("selected");
        });

        button.classList.add("selected");

        $("mood-reply").textContent =
            MOOD_REPLIES[button.dataset.mood];

        updateTimestamp(button.closest(".card"));
    });
});

$("gift-form").addEventListener("submit", event => {
    event.preventDefault();

    const name = $("gift-name").value.trim();

    if (!name) return;

    $("gift-result").textContent =
        `🎁 Для ${name}: «Нехай твоя дорога буде безпечною, а кожен день приносить відкриття!»`;

    $("gift-name").value = "";
});

$("secret-form").addEventListener("submit", event => {
    event.preventDefault();

    const word = $("secret-input").value.trim().toLowerCase();
    const result = $("secret-result");

    if (["артефакт", "квест2026", "пароль"].includes(word)) {
        result.textContent =
            "✨ Таємне слово прийнято! Справжній скарб — це досвід, який ти здобуваєш у дорозі.";

        result.classList.add("success");
    } else {
        result.textContent =
            "Поки що нічого не сталося. Спробуй інше слово.";

        result.classList.remove("success");
    }

    $("secret-input").value = "";
});

if (currentQuest) {
    $("quest-text").textContent = currentQuest;
    $("quest-status").textContent =
        "Твій незавершений квест відновлено.";
    $("complete-quest-button").disabled = false;
}

save();
renderInventory();
renderHistory();
currentInventory = [...saved.inventory];
updateMainButton();
