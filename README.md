<div dir="rtl">

# يو-جي-أو! روغ ديوليست — النسخة العربية

لعبة بناء مجموعات (Deckbuilder) فردية بأسلوب Roguelike مبنية على مبارزات
يو-جي-أو!، تختار فيها مبارزًا، وتفتح حزمًا من حقبة 2005، وتجمع الآثار
(Relics) والبطاقات، وتخوض حملة من تسع مبارزات ضد الحاسوب.

هذا المستودع نسخة عربية (Fork) من مشروع
[Thronior/ygo-rogue-duelist](https://github.com/Thronior/ygo-rogue-duelist)
مفتوح المصدر، ويضيف تعريبًا للبطاقات والواجهة وحزمة بطاقات **Vanquish Soul**
وتطبيق أندرويد مستقلًا. المشروع الأصلي غير رسمي، وبطاقات يو-جي-أو! وشخصياتها
ورسومها وموسيقاها ملك لأصحابها. README الأصلي بالإنجليزية في
[README.en.md](README.en.md).

## المشروع الأصلي والمطوّر

اللعبة كلها — الفكرة والكود ومحرك المبارزات والذكاء الاصطناعي والمحتوى — من
تطوير **Thronior**، صاحب مشروع
[Yu-Gi-Oh! Rogue Duelist](https://github.com/Thronior/ygo-rogue-duelist)
([صفحة اللعبة على itch.io](https://thronior.itch.io/ygo-rogue)). هذه النسخة
مبنية على عمله عند الإصدار v0.2.53، ولا شيء فيها يقلّل من فضله.

إن أعجبتك اللعبة فادعمه: العب النسخة الأصلية، وامنح المستودع نجمة، وشارك
اللعبة. تفاصيل الإسناد والحقوق كاملة في [ATTRIBUTION.md](ATTRIBUTION.md).

## ما الذي تضيفه هذه النسخة؟

- **واجهة عربية من اليمين إلى اليسار (RTL)** مع خط عربي مناسب، ضمن نظام
  اللغات الموجود في اللعبة أصلًا.
- **أسماء البطاقات ونصوص تأثيراتها بالعربية** لكل بطاقات اللعبة البالغ عددها
  2,157، مصدرها موقع Arab-Duelists، مع تعريب أزرار التأثيرات أيضًا.
- **صور البطاقات بالعربية** تُركَّب على نسخة البناء فقط، دون المساس بأصول
  المشروع الأصلية.
- **14 بطاقة Vanquish Soul** مضافة من قاعدة بيانات المحرك (CDB)، مع نصوصها
  وصورها العربية وسكربتاتها، ومعها حزمة تعزيز خاصة
  `CUSTOM-VANQUISH-SOUL`.
- **تطبيق أندرويد منفصل** بمعرّف `com.shadowrun.game.arabic`، يُثبَّت بجانب
  اللعبة الأصلية ولا يمسّها ولا يمسّ حفظاتها.

## التنزيل والتثبيت على أندرويد

نزّل من صفحة [الإصدارات](https://github.com/yahyaayman111/ygo-rogue-duelist/releases/latest):
[YGO-Rogue-Arabic.apk](https://github.com/yahyaayman111/ygo-rogue-duelist/releases/latest/download/YGO-Rogue-Arabic.apk)
(حوالي 238 ميغابايت).

1. نزّل ملف APK إلى هاتفك.
2. افتح الملف واسمح بتثبيت التطبيقات من هذا المصدر إن طلب أندرويد ذلك.
3. إن ظهر تحذير Play Protect، اختر **مزيد من التفاصيل ← التثبيت على أي حال**.
4. سيظهر التطبيق باسم **Yu-Gi-Oh: Rogue Duelist العربية**.
5. إن فتح باللغة الإنجليزية، اذهب إلى **Settings ← Language ← العربية**.

التطبيق موقّع بمفتاح خاص بهذا المشروع، لذلك لا يستطيع تحديث اللعبة الأصلية
ولا العكس. لنقل تقدّمك من اللعبة الأصلية استخدم **Settings ← Saved Data**
وأدخل رمز الحفظ في النسخة العربية. احتفظ باللعبة الأصلية مثبّتة حتى تتأكد من
عمل النسخة الجديدة.

## بناء التطبيق من المصدر

المتطلبات: Python 3، وNode.js، وJDK وAndroid SDK (يضعهما المشروع في
`dependencies/android` أو استخدم نسخة مثبّتة عندك).

```powershell
# من جذر المستودع
python tools/i18n/bootstrap_ar.py
python tools/i18n/build_bundles.py
node android/test_i18n.mjs

$env:ANDROID_APK_OUTPUT='D:\Projects\ygo-rogue-arabic\releases\YGO-Rogue-Arabic.apk'
python tools/build_android.py
```

يولّد البناء ملفات المحتوى وبانل اللغة العربية ويطبّق صور البطاقات العربية،
ثم يوقّع الحزمة بمفتاح `android/signing/private-experiment.jks` (غير موجود في
المستودع، أنشئ مفتاحك الخاص).

## إضافة بطاقات وترجمة

1. ضع معرّف البطاقة (Passcode) في `data/official-card-requests.json`، وأضف
   `"setcodes": [406]` إن كانت قاعدة البيانات المرفقة تفتقد رمز الأصل.
2. ولّد السجلات:

   ```powershell
   python tools/add_official_cards.py
   ```

3. استورد النص والصورة العربية:

   ```powershell
   python tools/import_arab_duelists.py --ids 29302858
   ```

4. تأكد من وجود سكربت المبارزة في `runtime/script/official/c<id>.lua`.
5. أضف البطاقة إلى حزمة في `data/custom-packs.json` ثم نفّذ
   `python tools/complete_custom_pack_references.py --apply`.

الشرح التقني الكامل (بالإنجليزية) في
[docs/ARABIC-MOD.md](docs/ARABIC-MOD.md)، ويغطي الحزم المخصّصة والبطاقات
المخصّصة وتوليد أغلفة الحزم.

## صور من اللعبة

لقطات من النسخة العربية داخل اللعبة (الواجهة، البطاقات، نصوص التأثيرات):

| القائمة | المقتنيات |
| --- | --- |
| ![القائمة الرئيسية بالعربية](docs/screenshots/01-menu.png) | ![المقتنيات وأسماء البطاقات بالعربية](docs/screenshots/03-collection.png) |

| تفاصيل البطاقة | الإعدادات |
| --- | --- |
| ![اسم البطاقة وتأثيرها بالعربية](docs/screenshots/04-card-details.png) | ![الإعدادات بالعربية](docs/screenshots/05-settings.png) |

| ملاحظات الإصدار | بدء جولة جديدة |
| --- | --- |
| ![ملاحظات الإصدار بالعربية](docs/screenshots/02-patch-notes.png) | ![اختيار المبارز بالعربية](docs/screenshots/06-new-run.png) |

## الاختبارات

```powershell
node android/test_i18n.mjs
python tools/test_custom_packs.py
python tools/test_expansion.py
```

## الحالة والقيود

- **الواجهة**: ترجمت كل نصوص الواجهة (أكثر من 5,100 نص) إلى العربية، مع فرض
  مصطلحات الموقع في ملف `data/i18n/ui/ar.overrides.json`. الترجمة آلية في
  معظمها، فقد تجد صياغة تحتاج تحسينًا؛ صحّحها في `data/i18n/ui/ar.json`
  وأعد البناء.
- **البطاقات**: أسماء البطاقات ونصوصها من Arab-Duelists. بطاقات قليلة
  (بطاقات قديمة لا صفحة لها على الموقع وبطاقات هذا المشروع المخصّصة) تُرجمت
  آليًا، وتبقى صورتها بالإنجليزية.
- **اللغة الافتراضية**: التطبيق يبدأ بالعربية عند أول تشغيل، ويمكن تغييرها من
  الإعدادات.
- **Vanquish Soul**: إحدى البطاقات الأربع عشرة (Rock of the Vanquisher)
  من نوع Link، واللعبة تعمل بقواعد حقبة 2005، لذا قد لا تعمل استدعاءات
  Link رغم وجود البطاقة وسكربتها. البطاقات الثلاث عشرة الأخرى عادية.
- **اللعب الجماعي**: النسخة العربية لا تستضيف خوادم لعب جماعي خاصة بها.

## الترخيص والحقوق

كود المشروع الأصلي منشور تحت رخصة CC0 1.0. المشروع غير رسمي وغير مرتبط
بشركة كونامي. بطاقات يو-جي-أو! وشخصياتها ورسومها وموسيقاها ملك لأصحابها،
ولا تُستخدم هنا إلا في مشروع خاص/تعليمي. راجع [ATTRIBUTION.md](ATTRIBUTION.md)
و`LICENSE` و`assets/CREDITS.md`.

## شكر وتقدير

- **Thronior**، مطوّر
  [Yu-Gi-Oh! Rogue Duelist](https://github.com/Thronior/ygo-rogue-duelist)،
  للمشروع الأصلي ومحرك المبارزات والذكاء الاصطناعي. ادعمه على
  [itch.io](https://thronior.itch.io/ygo-rogue).
- [Arab-Duelists](https://arab-duelists.com/) لأسماء البطاقات ونصوصها
  وصورها العربية.
- مشروع EDOPro وYGOPro وocgcore لمحرك القواعد والسكربتات.
- كل مصادر الأصول الأخرى في [assets/CREDITS.md](assets/CREDITS.md).

</div>
