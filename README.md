# سيبهالي — النشر بالـ API (قرار ق-003)

ريبو خاص بسيبهالي لوحده. ممنوع أي مفتاح أو حساب لحاسب أو الأثر أو صندوق الأفكار.

| المنصة | الطريقة | المفاتيح (GitHub Secrets) |
|---|---|---|
| يوتيوب @sebhalyeg | YouTube Data API (videos.insert، resumable) | `YT_CLIENT_ID`، `YT_CLIENT_SECRET`، `YT_REFRESH_TOKEN` |
| فيسبوك sebhalyeg | Graph API `/{page}/videos` | `FB_PAGE_TOKEN` (توكن الصفحة، مابيخلصش)؛ `FB_PAGE_ID` اختياري |
| إنستجرام @sebhalyeg | Graph API REELS (`/media` ثم `/media_publish`) | نفس `FB_PAGE_TOKEN`؛ `IG_USER_ID` اختياري (بيتجاب من الصفحة) |
| تيك توك @sebhalyeg | Buffer API (GraphQL، `createPost`) | `BUFFER_API_KEY`، `BUFFER_TIKTOK_CHANNEL_ID` (اختياري) |

Variables (مش سرية): `PUBLISHING_ENABLED` (تفضل `false` لحد ما الأثر يخلص إطلاقه وموافقة محمد)، `MEDIA_BASE_URL` (لينك عام للفيديوهات، لأن Buffer وإنستجرام بياخدوا الفيديو من لينك).

## إزاي بيشتغل
- `content/schedule.csv` = نسخة من `نشر/22_جدول_النشر_الشهر_الأول.csv`. الكابشن بيتاخد منه بالحرف، والسكريبت بيرفض أي كابشن ناقصه سطر الإفصاح أو `#صنع_بالذكاء_الاصطناعي`. الصفوف «ريل جديد» من غير سكريبت مابتتنشرش.
- الفيديوهات في الريبو العام `sebhaly-media` بس: `reels/01.mp4` … و`long/01.mp4` (يوتيوب بينزّلها من هناك قبل الرفع).
- **prepare** الصبح: يوتيوب (`publishAt`) وفيسبوك (`scheduled_publish_time`) وتيك توك (`customScheduled`) بيتجدولوا على المنصة نفسها، فالميعاد مايتأثرش لو GitHub اتأخر.
- **slot** وقت الميعاد: إنستجرام (مافيهوش جدولة بالـ API) + أي حاجة فاتت.
- **الاحتياطي:** تشغيلة تانية بعد 38 دقيقة، وأي بوست فات ميعاده لحد 6 ساعات بيتنشر في أول تشغيلة بعده. كل بوست ليه مفتاح في `state/posted.json` فمابيتنشرش مرتين.
- **check** يومي: عدد البوستات والفشل في آخر 24 ساعة (`state/summary.json`) لصفحة الحالة.
- التجربة: Actions → publish → Run workflow → mode `test` (يوتيوب unlisted، فيسبوك unpublished، تيك توك بوست حقيقي).

## تقديرات (بالكود، 2026-11-29)
- Buffer: 2 ريل في اليوم = 60 createPost + 30 فحص + 2 إعداد = **92 طلب في الشهر من 1000** (9.2٪). لو 5 في اليوم = 182 (18.2٪).
- GitHub Actions (ريبو خاص، 2000 دقيقة ببلاش): ≈ 614 دقيقة في الشهر (تقدير: 17 دقيقة في اليوم + 13 فيديو طويل × 8، يعني 30.7٪).

## «النجاح يتعاد» (كل جمعة)
- `python -m publisher.main winners` (كرون الجمعة 05:07 UTC أو Run workflow → mode `winners`) ← `state/winners/<date>.md/.json`: ترتيب البوستات بمعادلة محمد، أعلى 3 وأوطى 3، الصلاحيات الناقصة، فحص الوصول.
- النسخ المعدّلة في `content/winners_queue.csv`. التفاصيل: `2_ARCHITECTURE.md` قسم 11 في ملفات المشروع.
