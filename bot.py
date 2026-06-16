import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor
from yt_dlp import YoutubeDL

# تنظیمات لاگ
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# توکن ربات
BOT_TOKEN = '8850260949:AAFi6v3p_W7jwDyDsABZZ_q9hKXSgANsbog'
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

# تنظیمات هوشمند برای دور زدن محدودیت‌ها و پیدا کردن دقیق آهنگ
YDL_OPTS = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    # اضافه کردن هدرهای شبیه‌ساز مرورگر برای جلوگیری از بلاک شدن توسط یوتیوب
    'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
}

async def download_song(query, file_id):
    filename = f"{file_id}.mp3"
    
    # لیست منابع جستجو به ترتیب اولویت
    # اول یوتیوب (با هدر جدید)، اگر نشد ساندکلاد
    sources = [f"ytsearch1:{query}", f"scsearch1:{query}"]
    
    loop = asyncio.get_event_loop()
    
    for source in sources:
        opts = YDL_OPTS.copy()
        opts['outtmpl'] = f"{file_id}.%(ext)s"
        try:
            with YoutubeDL(opts) as ydl:
                # اجرای دانلود در ترد جداگانه
                await loop.run_in_executor(None, lambda: ydl.download([source]))
            
            if os.path.exists(filename):
                return True
        except Exception as e:
            logger.error(f"Error with source {source}: {e}")
            continue
            
    return False

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    await message.reply("سلام! اسم آهنگ، خواننده یا متن شعر رو بفرست. 🎵\nمثلاً: مجتبی دربیدی جیگر گوشه")

@dp.message_handler()
async def handle_message(message: types.Message):
    query = message.text
    status = await message.reply(f"🔍 در حال جستجوی عمیق برای:\n«{query}»")
    
    file_id = f"song_{message.message_id}"
    filename = f"{file_id}.mp3"

    # تلاش برای دانلود
    success = await download_song(query, file_id)

    if success and os.path.exists(filename):
        try:
            with open(filename, 'rb') as f:
                # ارسال فایل اصلی
                await message.reply_audio(f, caption=f"✅ آهنگ درخواستی: {query}")
                # ارسال ویس
                f.seek(0)
                await message.reply_voice(f, caption=f"🎤 نسخه صوتی")
            
            os.remove(filename)
            await status.delete()
        except Exception as e:
            await status.edit_text(f"❌ خطا در ارسال فایل: {e}")
    else:
        await status.edit_text("❌ متاسفانه آهنگ پیدا نشد.\n\n💡 پیشنهاد: اسم خواننده و آهنگ را با هم بنویسید.")

if __name__ == '__main__':
    print("ربات با استراتژی جدید روشن شد...")
    executor.start_polling(dp, skip_updates=True)
