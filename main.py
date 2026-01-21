import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    CallbackQuery
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Токен берём из переменных окружения (так нужно для Render)
TOKEN = os.getenv("TOKEN")

bot = Bot(TOKEN)
dp = Dispatcher()

# inline_message_id -> { user_id: "like" | "dislike" }
votes = {}


def count_votes(msg_id):
    likes = sum(1 for v in votes[msg_id].values() if v == "like")
    dislikes = sum(1 for v in votes[msg_id].values() if v == "dislike")
    return likes, dislikes


def build_keyboard(likes: int, dislikes: int):
    kb = InlineKeyboardBuilder()
    kb.button(text=f"👍 {likes}", callback_data="vote_like")
    kb.button(text=f"👎 {dislikes}", callback_data="vote_dislike")
    return kb.as_markup()


@dp.inline_query()
async def inline_handler(query: InlineQuery):
    text = query.query or " "

    result = InlineQueryResultArticle(
        id="vote",
        title="👍 / 👎",
        description="Голосование",
        input_message_content=InputTextMessageContent(
            message_text=text
        ),
        reply_markup=build_keyboard(0, 0)
    )

    await query.answer([result], cache_time=1)


@dp.callback_query(F.data.in_(["vote_like", "vote_dislike"]))
async def vote_handler(call: CallbackQuery):
    msg_id = call.inline_message_id
    user_id = call.from_user.id

    if msg_id not in votes:
        votes[msg_id] = {}

    new_vote = "like" if call.data == "vote_like" else "dislike"
    old_vote = votes[msg_id].get(user_id)

    # Если нажал то же самое — ничего не делаем
    if old_vote == new_vote:
        await call.answer("Ты уже выбрал", show_alert=False)
        return

    # Записываем / меняем голос
    votes[msg_id][user_id] = new_vote

    likes, dislikes = count_votes(msg_id)

    await bot.edit_message_reply_markup(
        inline_message_id=msg_id,
        reply_markup=build_keyboard(likes, dislikes)
    )

    await call.answer("Голос учтён", show_alert=False)


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
