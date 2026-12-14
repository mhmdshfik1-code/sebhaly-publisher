# سيبهالي v2 — فريق محترف جنب v1 (بدأ 2026-12-14)

**الفرع:** `claude/project-thread-yq9nr0` في الريبوهين. **v1 مااتلمسش:** نفس الكود والمواعيد. الإضافة الوحيدة في v1 بعد الدمج: قراية أرقام تيك توك (قياس بس، مابيغيرش نشر).

| الملف | إيه |
|---|---|
| `01_جرد_الفريق.md` | كل «موظف»: بيعمل إيه، مستواه، أضعف 3 نقط، الدليل بالأرقام |
| `02_المعايير_والمراجع.md` | benchmarks بمصادرها + checklist المراجع بالدرجات |
| `03_خطة_30_يوم.md` | المؤشرات اليومية + الأسوأ/المتوسط/الأحسن |
| `04_قبل_وبعد.md` | 3 أمثلة من شغلنا الفعلي |
| `reviewer/score.py` | المراجع المستقل بالكود (الحد 8.5/10) |
| `ab/assign_slots.py` · `ab/compare.py` | توزيع v2 على 20٪ من الخانات + المقارنة |
| `analysis/inventory.py` | أرقام الجرد من `state/audit.json` |
| ريلز v2 | `/mnt/project-files/v2/reels/401..403` + `kit_v2.py` |

**التشغيل:** `audit` (قراية بس) بيتشغل على الفرع: `gh api -X POST repos/mhmdshfik1-code/sebhaly-publisher/actions/workflows/publish.yml/dispatches -f ref=claude/project-thread-yq9nr0 -f 'inputs[mode]=audit'`.
