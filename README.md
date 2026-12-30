# Video to MP3 — Web + Android starter

واجهة عربية لتحويل **روابط الفيديو المسموح باستخدامها** إلى MP3 بجودات 64/128/192/256/320 kbps.
المشروع يتكون من:
- `web/`: واجهة ويب متجاوبة (يمكن نشرها كموقع).
- `server/`: API باستخدام FastAPI وFFmpeg وyt-dlp.
- `android/`: تعليمات تغليف واجهة الويب كتطبيق Android باستخدام Capacitor.

## متطلبات التشغيل
- Python 3.10+
- FFmpeg مثبت على الخادم ومتاح في PATH
- Node.js 20+ وnpm (للواجهة وAndroid)
- Android Studio (لبناء APK)

## تشغيل الخادم محلياً
```bash
cd server
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
تأكد من تثبيت FFmpeg:
```bash
ffmpeg -version
```

## تشغيل الواجهة
افتح نافذة طرفية ثانية:
```bash
cd web
npm install
npm run dev
```
ثم افتح العنوان الذي يظهر في الطرفية. الواجهة تتصل افتراضياً بـ `http://127.0.0.1:8000`.
لتغيير عنوان API، أنشئ `web/.env`:
```env
VITE_API_BASE_URL=https://your-api.example.com
```

## بناء الويب
```bash
cd web
npm run build
```
انشر محتويات `web/dist` على استضافة static مثل Cloudflare Pages أو Vercel، وانشر `server` على خادم يدعم FFmpeg والمهام الخلفية.

## تغليف Android
بعد نشر الواجهة على HTTPS:
```bash
cd web
npm install
npm install @capacitor/core @capacitor/cli @capacitor/android
npx cap init "Video to MP3" "com.example.videotomp3" --web-dir dist
```
أنشئ `web/capacitor.config.ts` واجعل `server.url` عنوان موقعك المنشور (موضح في `android/capacitor.config.example.ts`)، ثم:
```bash
npm run build
npx cap add android
npx cap sync android
npx cap open android
```
من Android Studio اختر Build > Build Bundle(s) / APK(s) > Build APK(s).

## تنبيه مهم
- هذا starter وليس خدمة مستضافة؛ لا يمكن تحويل الروابط فعلياً حتى تشغّل الخادم وتثبّت FFmpeg.
- دعم المواقع يختلف حسب الموقع، وقد تتغير سياساته أو آليات الوصول. استخدم الروابط التي تملكها أو لديك إذن بتنزيلها وتحويلها. لا يتجاوز المشروع DRM أو الاشتراكات أو قيود الوصول.
- قبل نشر الخدمة للعامة أضف مصادقة/حصص استخدام، rate limiting، تخزيناً مؤقتاً، تنظيفاً دورياً، ومراقبة تكاليف الخادم. لا تضع أسراراً في الواجهة.
