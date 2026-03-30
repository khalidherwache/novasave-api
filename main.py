from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
import yt_dlp
import re

app = FastAPI(title="NovaSave Extraction API")

# ⚠️ إعدادات الأمان: السماح لموقعك (بلوجر) فقط بالاتصال بالسيرفر
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # للاختبار. عند النشر الفعلي ضع رابط بلوجر:["https://your-site.blogspot.com"]
    allow_methods=["POST"],
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: HttpUrl

def extract_video_info(url: str):
    # إعدادات yt-dlp ليكون سريعاً وآمناً
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True, # لا تحمل الفيديو للسيرفر أبداً! (لحماية السيرفر من الامتلاء)
        'extract_flat': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # تصفية الصيغ المتاحة
            formats =[]
            
            # مثال لفلترة مبسطة: سحب أفضل جودة فيديو وأفضل جودة صوت
            for f in info.get('formats',[]):
                # فلترة الفيديوهات التي تحتوي على صوت وصورة معاً
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    formats.append({
                        "type": "video",
                        "quality": f.get('format_note', 'HD'),
                        "url": f.get('url')
                    })
            
            # إضافة صيغة الصوت
            for f in info.get('formats',[]):
                if f.get('vcodec') == 'none' and f.get('acodec') != 'none':
                    formats.append({
                        "type": "audio",
                        "quality": "Audio",
                        "url": f.get('url')
                    })
                    break # نأخذ أول صيغة صوتية فقط
            
            # إزالة التكرار من الصيغ
            unique_formats = {f['quality']: f for f in formats}.values()

            return {
                "title": info.get('title', 'Unknown Title'),
                "thumbnail": info.get('thumbnail', ''),
                "duration": f"{info.get('duration', 0) // 60}:{info.get('duration', 0) % 60:02d}",
                "formats": list(unique_formats)
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/extract")
async def extract_url(request: URLRequest):
    # 🛡️ حماية إضافية (Regex Validation)
    url = str(request.url)
    if not re.match(r'^https?://', url):
        raise HTTPException(status_code=400, detail="Invalid URL format.")
    
    data = extract_video_info(url)
    return data
