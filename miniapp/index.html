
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
  "Якщо стежка стала важкою, зроби привал. Відпочинок — теж частина дороги.",
  "Не бійся змінювати маршрут, якщо зрозумів, що шукаєш інше.",
  "Пам’ятай: сміливість — це не відсутність страху, а рух попри нього."
];

const DIRECTION_REPLIES = [
  "Північ кличе тих, хто шукає ясність. Південь — тих, хто шукає тепло.",
  "Іди туди, де цікавість сильніша за сумніви.",
  "Коли не знаєш, куди рушити, обери один маленький крок уперед.",
  "Зірки не вказують одну стежку. Вони лише нагадують, що вибір за тобою."
];

// Фрази настрою провідника
const MOOD_PHRASES = [
  "Сповнений енергії та готовий підкорювати гори!",
  "Задумливо дивлюся на зоряне небо...",
  "Трохи втомився біля багаття, але вже чекаю на новий похід.",
  "Сьогодні душа просить тиші, спокою та гарячого чаю.",
  "Відчуваю, що попереду на нас чекає велика пригода!"
];

const MOOD_REPLIES = {
  "радість": "Нехай ця радість зігріває тебе й тих, хто поруч. Збережи цей момент у пам’яті!",
  "сум": "Сум — теж частина дороги. Не потрібно поспішати: дай собі час і поговори з людиною, якій довіряєш.",
  "втома": "Втома підказує, що час перепочити. Відклади справи, випий води й дозволь собі відновитися.",
  "тривога": "Зроби повільний вдих і видих. Спробуй зосередитися на тому, що можеш зробити просто зараз.",
  "злість": "Зроби паузу, перш ніж діяти. Кілька хвилин спокою допоможуть обрати правильні слова.",
  "самотність": "Навіть у довгій дорозі можна знайти супутника. Напиши другу або поговори з близькою людиною."
};

const STORAGE_KEY = "quest-guide-save-v2";

const $ = (id) => document.getElementById(id);

const randomItem = (items) =>
  items[Math.floor(Math.random() * items.length)];

// Лічильник дій за поточний сеанс
let clickCount = 0;

// Оновлення часу картки
function updateTimestamp(card) {
  const timestamp = card.querySelector(".timestamp");

  if (timestamp) {
    timestamp.textContent =
      `Оновлено о ${new Date().toLocaleTimeString()}`;
  }
}

// Запис виконаної дії
function recordAction(card) {
  clickCount++;

  $("action-count").textContent = clickCount;

  updateTimestamp(card);
}

// Завантаження збережених даних
function loadSave() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};

    return {
      completed: Number.isInteger(data.completed) && data.completed >= 0
        ? data.completed : 0,

      inventory: Array.isArray(data.inventory)
        ? data.inventory.filter(x => typeof x === "string") : [],

      history: Array.isArray(data.history)
        ? data.history.filter(x => typeof x === "string") : [],

      currentQuest: typeof data.currentQuest === "string"
        ? data.currentQuest : null
    };

  } catch {
    return {
      completed: 0,
      inventory: [],
      history: [],
      currentQuest: null
    };
  }
}

let saved = loadSave();
let currentQuest = saved.currentQuest;

// Збереження прогресу
function save() {
  try {
    saved.currentQuest = currentQuest;

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(saved)
    );

  } catch (error) {
    console.error("Не вдалося зберегти прогрес:", error);

    $("quest-status").textContent =
      "Не вдалося зберегти дані. Перевір вільне місце або налаштування браузера.";
  }

  updateStats();
}

// Оновлення статистики
function updateStats() {
  $("quest-count").textContent = saved.completed;
  $("item-count").textContent = saved.inventory.length;
}

// Відображення наплічника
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
    remove.setAttribute("aria-label", `Видалити ${item}`);

    remove.addEventListener("click", () => {
      saved.inventory.splice(index, 1);

      save();
      renderInventory();

      recordAction($("inventory-list").closest(".card"));
    });

    li.append(name, remove);

    list.appendChild(li);
  });
}

// Історія виконаних квестів
function renderHistory() {
  const list = $("history-list");

  list.replaceChildren();

  if (saved.history.length === 0) {
    const li = document.createElement("li");

    li.className = "empty";
    li.textContent = "Тут з’являться виконані завдання";

    list.appendChild(li);
    return;
  }

  saved.history.forEach((quest, index) => {
    const li = document.createElement("li");

    li.className = "history-item";

    const label = document.createElement("span");
    label.textContent = quest;

    const number = document.createElement("small");
    number.textContent = `#${saved.history.length - index}`;

    li.append(label, number);

    list.appendChild(li);
  });
}

// Отримання нового квесту
$("quest-button").addEventListener("click", () => {
  currentQuest = randomItem(QUEST_TASKS);

  $("quest-text").textContent = currentQuest;

  $("quest-status").textContent =
    "Коли завершиш завдання, натисни «Я виконав».";

  $("complete-quest-button").disabled = false;

  save();

  recordAction($("quest-button").closest(".card"));
});

// Виконання квесту
$("complete-quest-button").addEventListener("click", () => {
  if (!currentQuest) return;

  saved.completed++;

  saved.history.unshift(currentQuest);

  currentQuest = null;

  $("quest-text").textContent =
    "Чудова робота! Нові пригоди вже чекають на тебе.";

  $("quest-status").textContent =
    "Завдання виконано. Твій досвід мандрівника зріс!";

  $("complete-quest-button").disabled = true;

  save();

  renderHistory();

  recordAction($("complete-quest-button").closest(".card"));

  updateTimestamp($("history-list").closest(".card"));
});

// Додавання предмета
$("item-form").addEventListener("submit", (event) => {
  event.preventDefault();

  const input = $("item-input");
  const item = input.value.trim();

  if (!item) return;

  saved.inventory.push(item);

  input.value = "";

  save();
  renderInventory();

  input.focus();

  recordAction($("item-form").closest(".card"));
});

// Пошук випадкового спорядження
$("inventory-button").addEventListener("click", () => {
  const available = INVENTORY_POOL.filter(
    item => !saved.inventory.includes(item)
  );

  if (available.length === 0) {
    $("quest-status").textContent =
      "Ти вже знайшов усі предмети зі списку спорядження!";

    recordAction($("inventory-button").closest(".card"));
    return;
  }

  const found = randomItem(available);

  saved.inventory.push(found);

  save();
  renderInventory();

  $("inventory-button").textContent = `Знайдено: ${found}`;

  window.setTimeout(() => {
    $("inventory-button").textContent =
      "Знайти випадкове спорядження";
  }, 1800);

  recordAction($("inventory-button").closest(".card"));
});

// Порада мандрівника
$("advice-button").addEventListener("click", () => {
  $("advice-text").textContent = randomItem(ADVICE_REPLIES);

  recordAction($("advice-button").closest(".card"));
});

// Підказка напрямку
$("direction-button").addEventListener("click", () => {
  $("direction-text").textContent = randomItem(DIRECTION_REPLIES);

  recordAction($("direction-button").closest(".card"));
});

// НОВЕ: настрій провідника
$("mood-button").addEventListener("click", () => {
  $("mood-text").textContent = randomItem(MOOD_PHRASES);

  recordAction($("mood-button").closest(".card"));
});

// Вибір настрою користувача
document.querySelectorAll(".mood-button").forEach((button) => {
  button.addEventListener("click", () => {

    document.querySelectorAll(".mood-button").forEach(item =>
      item.classList.remove("selected")
    );

    button.classList.add("selected");

    $("mood-reply").textContent =
      MOOD_REPLIES[button.dataset.mood];

    recordAction(button.closest(".card"));
  });
});

// Подарунок мандрівнику
$("gift-form").addEventListener("submit", (event) => {
  event.preventDefault();

  const input = $("gift-name");
  const name = input.value.trim();

  if (!name) {
    $("gift-result").textContent =
      "Спочатку введи ім’я мандрівника.";

    recordAction($("gift-form").closest(".card"));
    return;
  }

  $("gift-result").textContent =
    `🎁 Для ${name}: «Нехай твоя дорога буде безпечною, а кожен день приносить відкриття!»`;

  input.value = "";

  recordAction($("gift-form").closest(".card"));
});

// Перевірка таємного слова
$("secret-form").addEventListener("submit", (event) => {
  event.preventDefault();

  const word = $("secret-input").value.trim().toLowerCase();

  const result = $("secret-result");

  if (["артефакт", "квест2026", "пароль"].includes(word)) {

    result.textContent =
      "✨ Таємне слово прийнято! Ти відкрив приховане послання: справжній скарб — це досвід, який ти здобуваєш у дорозі.";

    result.classList.add("success");

  } else {

    result.textContent =
      "Поки що нічого не сталося. Спробуй інше слово.";

    result.classList.remove("success");
  }

  $("secret-input").value = "";

  recordAction($("secret-form").closest(".card"));
});

// Відновлення незавершеного квесту
if (currentQuest) {
  $("quest-text").textContent = currentQuest;

  $("quest-status").textContent =
    "Твій незавершений квест відновлено.";

  $("complete-quest-button").disabled = false;
}

// Початкове завантаження сторінки
updateStats();

renderInventory();

renderHistory();
