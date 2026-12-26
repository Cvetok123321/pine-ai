import asyncio, json, os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from urllib.parse import urlsplit
from aiogram import Bot
from fastapi import FastAPI, Header, HTTPException, UploadFile, Form, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .ai import translate, AIError
from .auth import verify_init_data
from .bot import dp
from .limit import allow

ROOT = Path(__file__).parent.parent
MIMES = {"audio/wav", "image/jpeg", "image/png", "image/webp"}

@asynccontextmanager
async def lifespan(_):
    bot = Bot(os.environ["BOT_TOKEN"])
    task = asyncio.create_task(dp.start_polling(bot, handle_signals=False))
    yield
    task.cancel(); await bot.session.close()

app = FastAPI(lifespan=lifespan)
webapp_url = urlsplit(os.getenv("WEBAPP_URL", ""))
webapp_origin = f"{webapp_url.scheme}://{webapp_url.netloc}" if webapp_url.scheme and webapp_url.netloc else ""
app.add_middleware(
    CORSMiddleware,
    allow_origins=[webapp_origin] if webapp_origin else [],
    allow_methods=["GET", "POST"],
    allow_headers=["X-Init-Data", "Content-Type"],
)

def user(x_init_data: str = Header("")):
    u = verify_init_data(x_init_data, os.environ["BOT_TOKEN"])
    if not u: raise HTTPException(401, "Откройте приложение через Telegram")
    if not allow(u["id"]): raise HTTPException(429, "Слишком часто, подождите минуту")
    return u

@app.post("/api/translate")
async def api_translate(target: str = Form(..., max_length=40), source: str = Form("auto", max_length=40),
        text: str = Form("", max_length=4000), file: Optional[UploadFile] = File(None), u=Depends(user)):
    data, mime = None, ""
    if file:
        mime, data = file.content_type, await file.read(8_000_001)
        if mime not in MIMES or len(data) > 8_000_000: raise HTTPException(415, "Нужно фото или запись до 8 МБ")
    if not (text or data): raise HTTPException(422, "Пустой запрос")
    try: return await translate(target, source, text, data, mime)
    except AIError as e: raise HTTPException(502, str(e))

@app.get("/api/rules")
def rules(): return json.loads((ROOT / "rules.json").read_text("utf-8"))

app.mount("/", StaticFiles(directory=ROOT / "web", html=True))
