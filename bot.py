from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils import executor

print("Скрипт запущен...")

TOKEN = "8394959398:AAHR5bAz19-W1tVhXsGgfu4gtfVBcJC9AgU"
ADMINS = [ 5384163081, 5853837791]  # сюда вставьте ID всех админов

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

# Расписание
schedule = {
    "Понедельник": ["Математика", "Физика", "Программирование"],
    "Вторник": ["Литература", "Химия", "Физкультура"],
    "Среда": ["Информатика", "Математика", "Английский"],
    "Четверг": ["Физика", "Химия", "История"],
    "Пятница": ["Программирование", "Физкультура", "Музыка"]
}

# Домашка
homework = {
    "Математика": "№12–14",
    "Физика": "Параграф 10",
    "Программирование": "Задача 1",
    "Литература": "Прочитать главу 3",
}

# Главное меню
main_menu = ReplyKeyboardMarkup(resize_keyboard=True)
main_menu.add(KeyboardButton("📅 Расписание"), KeyboardButton("📘 Домашка"))
main_menu.add(KeyboardButton("ℹ️ Инфо"))

# ===========================
# /start
@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    await message.answer("Привет! Я бот группы 📚", reply_markup=main_menu)

# Клавиатура с днями недели
def days_keyboard():
    kb = InlineKeyboardMarkup()
    for day in schedule.keys():
        kb.add(InlineKeyboardButton(day, callback_data=f"day:{day}"))
    return kb

# Расписание
@dp.message_handler(lambda m: m.text == "📅 Расписание")
async def show_days(message: types.Message):
    await message.answer("Выбери день недели:", reply_markup=days_keyboard())

# Обработка выбора дня недели
@dp.callback_query_handler(lambda c: c.data.startswith("day:"))
async def show_day_schedule(query: types.CallbackQuery):
    day = query.data.split(":")[1]
    items = schedule[day]

    kb = InlineKeyboardMarkup()
    for i, item in enumerate(items):
        row = [InlineKeyboardButton(f"{i+1}. {item}", callback_data="ignore")]
        if query.from_user.id in ADMINS:
            row.append(InlineKeyboardButton("✏️", callback_data=f"edit:schedule:{day}:{i}"))
            row.append(InlineKeyboardButton("🗑", callback_data=f"delete:schedule:{day}:{i}"))
        kb.add(*row)
    await query.message.edit_text(f"📅 {day}:", reply_markup=kb)

# Домашка
@dp.message_handler(lambda m: m.text == "📘 Домашка")
async def show_homework(message: types.Message):
    text = "📘 Домашка:\n\n"
    for subject, hw in homework.items():
        text += f"{subject}: {hw}\n"

    kb = InlineKeyboardMarkup()
    if message.from_user.id in ADMINS:
        for i, subject in enumerate(homework.keys()):
            kb.add(
                InlineKeyboardButton("✏️", callback_data=f"edit:homework:{subject}:{i}"),
                InlineKeyboardButton("🗑", callback_data=f"delete:homework:{subject}:{i}")
            )
    await message.answer(text, reply_markup=kb if message.from_user.id in ADMINS else None)


# Инфо
@dp.message_handler(lambda m: m.text == "ℹ️ Инфо")
async def info(message: types.Message):
    await message.answer("Я бот, который помогает группе с расписанием и домашкой 😉")

# Обработка редактирования/удаления
@dp.callback_query_handler(lambda c: c.data.startswith(("edit:", "delete:")))
async def inline_actions(query: types.CallbackQuery):
    parts = query.data.split(":")
    action, type_, day_or_subject, index = parts[0], parts[1], parts[2], int(parts[3])

    if query.from_user.id not in ADMINS:
        await query.answer("❌ Нет доступа", show_alert=True)
        return

    if type_ == "schedule":
        items = schedule[day_or_subject]
    else:
        items = list(homework.keys())

    if action == "delete":
        removed = items.pop(index)
        if type_ == "homework":
            homework.pop(removed)
        await query.message.edit_text(f"🗑 Удалено: {removed}")
    elif action == "edit":
        dp.current_edit = (type_, day_or_subject, index)
        await query.message.answer(f"✏️ Отправь новое значение для {items[index]}")
    await query.answer()

# Получение нового значения при редактировании
@dp.message_handler(lambda m: hasattr(dp, "current_edit"))
async def edit_text(message: types.Message):
    type_, day_or_subject, index = dp.current_edit

    if type_ == "schedule":
        old = schedule[day_or_subject][index]
        schedule[day_or_subject][index] = message.text
        await message.answer(f"✏️ Изменено:\n{old} → {message.text}")
    elif type_ == "homework":
        keys = list(homework.keys())
        old_key = keys[index]
        old_value = homework[old_key]
        homework.pop(old_key)
        homework[message.text] = old_value
        await message.answer(f"✏️ Изменено:\n{old_key} → {message.text}")

    del dp.current_edit

# ===========================
if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
