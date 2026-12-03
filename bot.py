import os
from dotenv import load_dotenv
from vkbottle.bot import Bot, Message
from analyzer import analyze

load_dotenv()  # читает ключ из файла .env
bot = Bot(os.environ["VK_TOKEN"])

LEVELS = {"low": "🟢 Низкий", "medium": "🟡 Средний", "high": "🔴 Высокий"}
ADVICE = {
    "low": "Явных угроз нет, но будь внимателен.",
    "medium": "Лучше не открывать ссылку и не вводить на сайте данные.",
    "high": "Не открывай ссылку и не вводи на сайте пароли и данные карты!",
}
HELP = ("Я проверяю ссылки на фишинг.\n"
        "Пришли мне ссылку, и я скажу, насколько она опасна и почему.")


@bot.on.message()
async def check(message: Message):
    words = [w for w in message.text.split() if "." in w]  # слова с точкой
    if not words:
        await message.answer(HELP)
        return

    result = analyze(words[0])
    reasons = "\n".join("• " + r for r in result["reasons"])
    text = (f"Риск: {LEVELS[result['level']]}, {result['risk_score']}/100\n\n"
            f"Почему:\n{reasons}\n\n{ADVICE[result['level']]}")
    await message.answer(text, dont_parse_links=True)


bot.run_forever()
