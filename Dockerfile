# استخدام نسخة بايثون خفيفة وسريعة
FROM python:3.11-slim

# تثبيت FFmpeg (السر الذي يجعل yt-dlp يعمل بكفاءة قصوى)
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# تحديد مجلد العمل داخل سيرفر جوجل
WORKDIR /app

# نسخ ملف المتطلبات وتثبيتها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# نسخ كود البايثون الخاص بك
COPY main.py .

# تشغيل السيرفر على البورت الذي يحدده جوجل
CMD["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"] 
