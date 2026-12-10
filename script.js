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

const MOOD_PHRASES = [
  "Сповнений енергії та готовий підкорювати гори!",
  "Задумливо дивлюся на зоряне небо...",
  "Трохи втомився біля багаття, але вже чекаю на новий похід.",
  "Сьогодні душа просить тиші, спокою та гарячого чаю.",
  "Відчуваю, що попереду на нас чекає велика пригода!"
];

const STORAGE_KEY = "quest-guide-save-v2";

const $ = (id) => document.getElementById(id);

const randomItem = (items) =>
  items[Math.floor(Math.random() * items.length)];

let clickCount = 0;

function updateTimestamp(card) {
  const timestamp = card?.querySelector(".timestamp");
  if (timestamp) {
    timestamp.textContent = `Оновлено о ${new Date().toLocaleTimeString()}`;
  }
}

function recordAction(card) {
  clickCount++;
  $("action-count").textContent = clickCount;
  updateTimestamp(card);
}

function loadSave() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY)) || {};
    return {
      completed: Number.isInteger(data.completed) && data.completed >= 0 ? data.completed : 0,
      inventory: Array.isArray(data.inventory) ? data.inventory.filter(x => typeof x === "string") : [],
      history: Array.isArray(data.history) ? data.history.filter(x => typeof x === "string") : [],
      currentQuest: typeof data.currentQuest === "string" ? data.currentQuest : null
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

function save() {
  try {
    saved.currentQuest = currentQuest;
    localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
  } catch (error) {
    console.error("Не вдалося зберегти прогрес:", error);
    $("quest-status").textContent =
      "Не вдалося зберегти дані. Перевір вільне місце або налаштування браузера.";
  }
  updateStats();
}

function updateStats() {
  $("quest-count").textContent = saved.completed;
  $("item-count").textContent = saved.inventory.length;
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
  $("quest-status").textContent = "Коли завершиш завдання, натисни «Я виконав».";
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
  $("quest-text").textContent = "Чудова робота! Нові пригоди вже чекають на тебе.";
  $("quest-status").textContent = "Завдання виконано. Твій досвід мандрівника зріс!";
  $("complete-quest-button").disabled = true;
  save();
  renderHistory();
  recordAction($("complete-quest-button").closest(".card"));
  updateTimestamp($("history-list").closest(".card"));
});

// Додавання предмета вручну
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
    $("quest-status").textContent = "Ти вже знайшов усі предмети зі списку спорядження!";
    recordAction($("inventory-button").closest(".card"));
    return;
  }

  const found = randomItem(available);
  saved.inventory.push(found);
  save();
  renderInventory();

  $("inventory-button").textContent = `Знайдено: ${found}`;
  window.setTimeout(() => {
    $("inventory-button").textContent = "Знайти випадкове спорядження";
  }, 1800);

  recordAction($("inventory-button").closest(".card"));
});

// Порада мандрівника
$("advice-button").addEventListener("click", () => {
  $("advice-text").textContent = randomItem(ADVICE_REPLIES);
  recordAction($("advice-button").closest(".card"));
});

// Напрямок шляху
$("direction-button").addEventListener("click", () => {
  $("advice-text").textContent = randomItem(DIRECTION_REPLIES);
  recordAction($("direction-button").closest(".card"));
});

// Настрій провідника
$("mood-button")?.addEventListener("click", () => {
  $("guide-mood").textContent = randomItem(MOOD_PHRASES);
  recordAction($("mood-button").closest(".card"));
});

// Початкова ініціалізація при відкритті
if (currentQuest) {
  $("quest-text").textContent = currentQuest;
  $("quest-status").textContent = "У тебе є активне завдання. Коли завершиш — натисни «Я виконав».";
  $("complete-quest-button").disabled = false;
}
updateStats();
renderInventory();
renderHistory();
