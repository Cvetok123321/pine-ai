import io, os, html
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from .ai import translate, AIError
from .limit import allow

dp = Dispatcher()

def em(i, ch): return f'<tg-emoji emoji-id="{i}">{ch}</tg-emoji>'

def keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
        text="Открыть PINE AI", web_app=WebAppInfo(url=os.environ["WEBAPP_URL"]),
        icon_custom_emoji_id="6030400221232501136")]])

@dp.message(CommandStart())
async def start(m: Message):
    await m.answer(
        f"<b>{em('6030400221232501136','🤖')} PINE AI</b>\n\n"
        f"{em('6039422865189638057','📣')} Отправьте текст, голосовое или фото, и я переведу.\n"
        f"{em('5891207662678317861','👤')} Для разговора с гостем откройте приложение.",
        parse_mode="HTML", reply_markup=keyboard())

async def reply(m: Message, bot: Bot, file=None, mime="", text=""):
    fail = em('5870657884844462243','❌')
    if not allow(m.from_user.id):
        return await m.answer(f"{em('5983150113483134607','⏰')} Слишком часто, подождите минуту.", parse_mode="HTML")
    if file and (file.file_size or 0) > 8_000_000:
        return await m.answer(f"{fail} Файл больше 8 МБ.", parse_mode="HTML")
    data = None
    if file:
        buf = io.BytesIO(); await bot.download(file, destination=buf); data = buf.getvalue()
    lang = m.from_user.language_code or "en"
    # на язык пользователя; если текст уже на нём, то на английский
    target = f"{lang}; if the source is already {lang}, use English"
    try: r = await translate(target, text=text, data=data, mime=mime)
    except AIError as e: return await m.answer(f"{fail} {e}", parse_mode="HTML")
    await m.answer(f"{em('5870633910337015697','✅')} {html.escape(r['translation'][:3500])}",
                   parse_mode="HTML", reply_markup=keyboard())

@dp.message(F.voice)
async def voice(m: Message, bot: Bot): await reply(m, bot, m.voice, "audio/ogg")

@dp.message(F.photo)
async def photo(m: Message, bot: Bot): await reply(m, bot, m.photo[-1], "image/jpeg")

@dp.message(F.text)
async def text(m: Message, bot: Bot): await reply(m, bot, text=m.text)
