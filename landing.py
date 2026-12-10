#!/usr/bin/env python3
"""Nabd Landing guide: docs/{ar,en}/nabd-landing/. Called from build.py.

Reads themes/nabd-landing schemas (sections/*.schema.json, layout.schema.json)
for every editor setting; copy is in src/content_landing.py. Pictures come from
the theme's capture tool (scripts/capture.py → .snap/out/*.png) and are kept as
JPG in assets/landing/.
"""
import json, re, subprocess
from pathlib import Path

import build as B
import content_landing as C

ROOT = Path(__file__).resolve().parent
SLUG = "nabd-landing"
PIC = ROOT / "assets" / "landing"


class LTheme:
    def __init__(self, path: Path):
        self.path = path
        self.layout = json.loads((path / "layout.schema.json").read_text())
        self.sections = {f.name[:-len(".schema.json")]: json.loads(f.read_text())
                         for f in sorted((path / "sections").glob("*.schema.json"))}
        self.version = json.loads((path / "package.json").read_text())["version"]

    def group(self, gid):
        return next(g for g in self.layout["groups"] if g["id"] == gid)


def import_pictures(theme: Path):
    """PNG captures → JPG (desktop 1440 wide for sections, 1200 for presets)."""
    src = theme / ".snap" / "out"
    if not src.exists():
        return
    PIC.mkdir(parents=True, exist_ok=True)
    for f in src.glob("*.png"):
        n = f.stem
        out = PIC / f"{n}.jpg"
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            continue
        w = "1200" if n.startswith(("sec-", "preset-")) else "4000" if n.startswith("full") else "780"
        args = ["--resampleWidth", "900"] if n.startswith("full-") else ["-Z", "1100" if n.startswith("mobile-") else w]
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "78", *args, str(f), "--out", str(out)], check=True, capture_output=True)


def pages(th: LTheme, lang):
    A = lambda ar, en: ar if lang == "ar" else en  # noqa: E731
    L, e, t = B.L, B.e, B.t
    pic = "../../assets/landing"
    P = []
    OPEN = (A("افتح محرر الصفحة", "Open the page editor"),
            A("من لوحة زد: المتجر الإلكتروني ← صفحات الهبوط ← «تخصيص» على صفحتك.", "In the Zid dashboard: Online store → Landing pages → Customize on your page."))
    PUB = (A("انشر", "Publish"),
           A("عاين على الكمبيوتر والجوال من أزرار المعاينة أعلى المحرر، ثم اضغط «نشر».", "Check desktop and mobile with the preview buttons at the top, then click Publish."))

    def shot(name, cap, bar):
        return B.shot(f"{pic}/{name}-{lang}.jpg", cap, bar, lang)

    # ---------------------------------------------------------------- start
    P.append(B.Page("install", A("التثبيت وإنشاء أول صفحة", "Install and create your first page"),
        A("ثبّت نبض من متجر صفحات الهبوط في زد، ثم أنشئ صفحة لمنتجك وطبّق قالبًا جاهزًا.",
          "Install Nabd Landing from Zid's landing page store, create a page for your product and apply a preset."),
        B.steps([
            (A("ثبّت القالب", "Install the theme"), A("المتجر الإلكتروني ← صفحات الهبوط ← قوالب صفحات الهبوط ← «تصفّح كل القوالب». ابحث عن «نبض» وثبّته.",
                                                     "Online store → Landing pages → Landing page themes → Browse all themes. Find Nabd Landing and install it.")
             + B.crumbs([A("المتجر الإلكتروني", "Online store"), A("صفحات الهبوط", "Landing pages")], lang)),
            (A("أنشئ صفحة", "Create a page"), A("اضغط «إنشاء صفحة هبوط». في الإعدادات اختر المنتج، وفي القالب اختر «القوالب المثبّتة» ← نبض ← «استخدام القالب»، ثم «إنشاء».",
                                              "Click Create landing page. In Settings pick the product; under Theme choose Installed themes → Nabd Landing → Use theme, then Create.")),
            (A("طبّق قالبًا جاهزًا", "Apply a preset"), A('الصفحة الجديدة تبدأ فارغة. افتح المحرر واختر قالبًا من <a href="presets.html">القوالب الجاهزة</a>، فتمتلئ الصفحة بالأقسام والنصوص بالعربية والإنجليزية.',
                                                       'A new page starts empty. Open the editor and pick one of the <a href="presets.html">presets</a>; the page fills with sections and copy in Arabic and English.')),
            (A("ضع كلامك وصورك", "Add your words and photos"), A('ابدأ بالواجهة الكبيرة وقسم المنتج. <a href="guide-first-page.html">دليل أول صفحة</a> يمشي معك قسمًا قسمًا.',
                                                                'Start with the hero and Product and order. <a href="guide-first-page.html">Your first page</a> walks you through each section.')),
            PUB,
            (A("فعّل الصفحة", "Make it live"), A("من قائمة صفحات الهبوط غيّر حالة الصفحة إلى منشورة وانسخ رابطها لحملتك. الرابط بصيغة متجرك/l/اسم-الصفحة.",
                                                "In the landing pages list set the page to published and copy its link for your campaign. The link looks like yourstore/l/page-name.")),
        ]) + B.note(A("المنتج المختار يجب أن يكون منشورًا ومتوفرًا. إن نفد، يتحول زر الطلب إلى «أبلغني عند التوفر» تلقائيًا.",
                      "The product must be published and in stock. If it sells out, the order button turns into Notify me automatically.")),
        group="start", file="01-install.md"))

    P.append(B.Page("editor", A("جولة في محرر الصفحة", "Tour of the page editor"),
        A("كل تعديل يتم في محرر زد: الأقسام في جهة، والمعاينة الحية في الجهة الأخرى.", "Every edit happens in the Zid editor: sections on one side, the live preview on the other."),
        shot("full-single", A("صفحة نبض كاملة بالقالب الافتراضي.", "A full Nabd page with the default preset."), "preview")
        + f'<div class="tw"><table class="st"><thead><tr><th>{A("العنصر", "Control")}</th><th colspan="2">{A("ماذا يفعل", "What it does")}</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{a}</td><td colspan=2>{b}</td></tr>" for a, b in [
            (A("اختر اللغة", "Select language"), A("لكل لغة نصوصها وصورها. بدّل هنا لتعديل النسخة الإنجليزية.", "Each language has its own text and images. Switch here to edit English.")),
            (A("سطح المكتب / الجوال", "Desktop / Mobile"), A("حجم المعاينة.", "The preview size.")),
            (A("المزيد ⋮", "More ⋮"), A("تصدير الإعدادات إلى ملف، استيرادها، أو فتح المعاينة في نافذة جديدة.", "Export settings to a file, import them, or open the preview in a new tab.")),
            (A("الإعدادات (الترس)", "Settings (gear)"), A("الخط والألوان والمواسم وشريط الشراء وواتساب.", "Font, colours, seasons, the purchase bar and WhatsApp.")),
            (A("محتوى الصفحة", "Page content"), A("الأقسام بالترتيب. اسحب ⋮⋮ للترتيب، والقلم للتعديل، و⋮ للإخفاء أو التكرار أو الحذف.", "Sections in order. Drag ⋮⋮ to reorder, the pencil to edit, ⋮ to hide, duplicate or delete.")),
            (A("إضافة قسم", "Add section"), A("يضيف أيًّا من أقسام نبض الستة عشر.", "Adds any of Nabd's 16 sections.")),
            (A("نشر", "Publish"), A("ينشر تعديلاتك للزوار.", "Makes your edits live.")),
        ]) + "</tbody></table></div>"
        + B.note(A("الإخفاء أفضل من الحذف للأقسام الموسمية مثل العدّاد: تعيدها في العرض القادم بنفس إعداداتها.",
                   "Hide rather than delete seasonal sections like the countdown: show them again next offer with the same settings.")),
        group="start", file="02-editor.md"))

    def pcard(key, name, stem, desc):
        return (f'<div class="pc"><img loading="lazy" src="{pic}/preset-{stem}-{lang}.jpg" alt=""><div><b>{e(L(name, lang))}</b>'
                f'<small class="ltr">{key}</small><p>{e(L(desc, lang))}</p></div></div>')
    mode = next(s for s in th.group("seasonal")["settings"] if s["id"] == "mode")
    sname = {o["value"]: o["label"] for o in mode["options"]}
    v2 = "".join(pcard(k, n, s, d) for k, n, s, d, g in C.PRESETS if g == "v2")
    cl = "".join(pcard(k, n, s, d) for k, n, s, d, g in C.PRESETS if g == "classic")
    se = "".join(f'<div class="sz"><img loading="lazy" src="{pic}/preset-season-{k}-{lang}.jpg" alt=""><div><b>{e(L(sname[k], lang))}</b><small class="ltr">season-{k}</small></div></div>'
                 for k in C.SEASON_PRESETS)
    P.append(B.Page("presets", A("القوالب الجاهزة", "Presets"),
        A("19 قالبًا جاهزًا: ثلاثة بالشكل الجديد، ثلاثة كلاسيكية، و13 موسمًا. كل قالب صفحة كاملة بالعربية والإنجليزية؛ اختر الأقرب ثم ضع منتجك.",
          "19 presets: three in the new look, three Classic and 13 seasons. Each is a complete page in Arabic and English; pick the closest and put your product in."),
        B.h2(A("الشكل الجديد (الافتراضي)", "The new look (default)"), "v2") + f'<div class="pgrid">{v2}</div>'
        + B.h2(A("الكلاسيكي", "Classic"), "classic") + f'<div class="pgrid">{cl}</div>'
        + B.h2(A("المواسم", "Seasons"), "seasons")
        + "<p>" + A("نسخة من «منتج واحد» أو «صندوق هدايا» أو «باقة» بألوان الموسم وشريطه ورسالته ونصوص إعلانه.",
                    "A copy of Single, Gift box or Duo with the season's colours, band, greeting and announcement copy.") + "</p>"
        + f'<div class="grid13">{se}</div>'
        + B.h2(A("تطبيق قالب", "Apply a preset"), "apply")
        + B.steps([OPEN,
                   (A("اضغط «معاينة القوالب»", "Click Preview presets"), A("الرابط أعلى قائمة الأقسام.", "The link above the sections list.")),
                   (A("قارن وطبّق", "Compare and apply"), A("تنقّل بين القوالب على الكمبيوتر والجوال، ثم «تطبيق». تُستبدل أقسام الصفحة بأقسام القالب.",
                                                          "Browse the presets on desktop and mobile, then Apply. The page's sections are replaced by the preset's.")),
                   PUB])
        + B.note(A("قبل التطبيق احفظ نسخة من إعداداتك: المزيد ⋮ ← تصدير. تستطيع استيرادها لاحقًا من المزيد ⋮ ← استيراد.",
                   "Before applying, save your settings: More ⋮ → Export. You can bring them back with More ⋮ → Import."), "warn:"),
        group="start", file="03-presets.md",
        toc=[("v2", A("الشكل الجديد", "New look")), ("classic", A("الكلاسيكي", "Classic")), ("seasons", A("المواسم", "Seasons")), ("apply", A("التطبيق", "Apply"))]))

    # ---------------------------------------------------------------- how-to guides
    G = []
    G.append(("guide-first-page", A("أول صفحة في 20 دقيقة", "Your first page in 20 minutes"),
        A("من صفحة فارغة إلى صفحة جاهزة للحملة، قسمًا قسمًا.", "From an empty page to a campaign-ready page, section by section."),
        B.steps([
            (A("طبّق «منتج واحد»", "Apply Single product"), A('من <a href="presets.html">القوالب الجاهزة</a>. ستحصل على كل الأقسام بنصوص تجريبية.', 'From <a href="presets.html">Presets</a>. You get every section with sample copy.')),
            (A("الواجهة الكبيرة", "The hero"), A('ارفع صورة منتجك وحده على خلفية سادة، واكتب العنوان في سطرين أو ثلاثة. السطر الملوّن يكمل الجملة («في كوب واحد»). <a href="s-hero.html">التفاصيل</a>.',
                                               'Upload your product alone on a plain backdrop and write the headline in two or three lines. The coloured line finishes the sentence (“in one cup”). <a href="s-hero.html">Details</a>.')),
            (A("الملاحظات والحقائق", "Notes and facts"), A("ثلاث ملاحظات حول المنتج (طعم، مكوّن، ميزة) وأربع حقائق قصيرة تحته (الوزن، المصدر…).", "Three notes around the product (taste, ingredient, benefit) and four short facts underneath (weight, origin…).")),
            (A("قسم المنتج", "Product and order"), A('العنوان والوصف، وصورة البطاقات، وملاحظات الباقات لكل حجم. <a href="guide-picture-cards.html">دليل البطاقات المصوّرة</a>.',
                                                     'Headline, description, the card photo and Pack card notes for each size. <a href="guide-picture-cards.html">Picture cards guide</a>.')),
            (A("ملف المنتج واللوحة", "Profile and mosaic"), A("المقاييس تصف المنتج بأرقام، واللوحة المرقّمة تشرح الاستخدام بالصور. احذف ما لا يناسب منتجك.", "Meters describe the product in numbers; the mosaic shows how to use it in photos. Hide what doesn't fit your product.")),
            (A("الآراء والأسئلة", "Reviews and FAQ"), A("آراء حقيقية بأسماء ومدن، ورقمان حقيقيان. في الأسئلة أجب عن الشحن والاسترجاع والاستخدام.", "Real reviews with names and cities, and two real figures. In the FAQ answer shipping, returns and use.")),
            (A("الإنجليزية", "English"), A('بدّل اللغة أعلى المحرر وراجع النصوص والصور. <a href="guide-two-languages.html">دليل اللغتين</a>.', 'Switch the language at the top of the editor and review text and images. <a href="guide-two-languages.html">Two languages</a>.')),
            PUB]), []))
    G.append(("guide-picture-cards", A("بطاقات الأحجام والطحنات المصوّرة", "Picture cards for sizes and grinds"),
        A("بدل أزرار «250 غ» و«1 كغ»، يرى الزائر بطاقات يكبر فيها منتجك مع الحجم، وبطاقات طحنة برسمة صغيرة.",
          "Instead of “250 g” and “1 kg” buttons, visitors see cards where your product grows with the size, and grind cards with a small drawing."),
        shot("sec-product", A("قسم المنتج: بطاقات الأحجام وبطاقات الطحنة.", "Product and order: size cards and grind cards."), "product")
        + B.h2(A("كيف يقرّر القالب", "How the theme decides"), "how")
        + "<p>" + A("خيار تكتب لقيمه شكل طحنة (حبوب كاملة، خشنة، ناعمة) في «ملاحظات الباقات» يظهر بطاقات طحنة. وأول خيار آخر يظهر بطاقات أحجام. ترتيب الخيارات في المنتج لا يهم.",
                    "An option whose values have a grind shape (whole, coarse, fine) in Pack card notes shows as grind cards. The first other option shows as size cards. The order of options on the product doesn't matter.") + "</p>"
        + B.h2(A("الخطوات", "Steps"), "steps")
        + B.steps([OPEN,
                   (A("افتح «المنتج والطلب»", "Open Product and order"), A("اضبط «التصميم» على «عرض بصري كبير» و«شكل الخيارات» على «بطاقات مصوّرة».", "Set Layout to Showcase and Option style to Picture cards.")),
                   (A("صورة البطاقات", "Card photo"), A("ارفع صورة أمامية للمنتج على خلفية سادة في «صورة البطاقات المصوّرة». إن تركتها فارغة تُستخدم أول صورة للمنتج.",
                                                       "Upload a front shot on a plain backdrop in Picture card photo. Left empty, the product's first image is used.")),
                   (A("ملاحظات الباقات", "Pack card notes"), A("لكل قيمة ملاحظة: القيمة كما في المنتج حرفيًا، سطر صغير («16 كوبًا»)، شارة («الأوفر») إن أردت، وشكل الطحنة لقيم الطحن فقط.",
                                                            "One note per value: the value exactly as on the product, a short line (“16 cups”), an optional badge (“Best value”), and a grind shape for grind values only.")),
                   PUB])
        + B.note(A("زد لا يترجم قيم الخيارات. إن كانت قيمك عربية فأضف لكل قيمة ملاحظة بكتابتها العربية وأخرى بالإنجليزية.",
                   "Zid doesn't translate option values. If yours are Arabic, add one note with the Arabic spelling and one with the English.")),
        [("how", A("كيف يقرّر القالب", "How it decides")), ("steps", A("الخطوات", "Steps"))]))
    G.append(("guide-stage-photo", A("صورة منتج تندمج مع الواجهة", "A product photo that melts into the hero"),
        A("الواجهة الكبيرة تضع منتجك على خلفية ملوّنة. هذه طريقة تصويره ليبدو كأنه واقف عليها.", "The hero puts your product on a coloured stage. Here's how to shoot it so it looks like it stands on it."),
        shot("sec-hero", A("الواجهة الكبيرة مع صورة مدموجة.", "The hero with a blended photo."), "hero")
        + B.steps([
            (A("صوّر على خلفية سادة فاتحة", "Shoot on a plain light backdrop"), A("ورق أو قماش بلون واحد، إضاءة نهار جانبية، والمنتج في المنتصف مع مساحة حوله.", "Paper or cloth in one colour, side daylight, the product centred with room around it.")),
            (A("مربّع 1400 × 1400", "Square, 1400 × 1400"), A("صدّر JPG أقل من 500 كيلوبايت.", "Export a JPG under 500 KB.")),
            (A("طابق اللون", "Match the colour"), A("في «الواجهة الكبيرة» اختر «لون خلفية الواجهة» من خلفية صورتك (استخدم أداة القطارة في الكمبيوتر).", "In the hero set Hero background colour to your photo's backdrop (use your computer's colour picker).")),
            (A("فعّل الدمج", "Turn on blending"), A("«دمج حواف الصورة مع الخلفية» يُخفي حواف الصورة. اللون نفسه يُستخدم خلف صور قسم المنتج.", "Blend photo edges into the background hides the photo's edges. The same colour is used behind the Product and order photos.")),
        ]) + B.note(A("صورة PNG بخلفية شفافة تعمل أيضًا، وتندمج مع أي لون.", "A PNG with a transparent background works too, on any colour.")), []))
    G.append(("guide-season", A("حملة موسمية في 5 دقائق", "A seasonal campaign in 5 minutes"),
        A("رمضان أو اليوم الوطني أو الجمعة البيضاء: ألوان الموسم ورسالته وعدّاد العرض، ثم الرجوع بعد الموسم.",
          "Ramadan, National Day or White Friday: the season's colours, greeting and offer countdown, then back after the season."),
        shot("preset-season-ramadan", A("قالب رمضان.", "The Ramadan preset."), "preview — ramadan")
        + B.steps([OPEN,
                   (A("فعّل الموسم", "Turn the season on"), A("الإعدادات ← الأوضاع الموسمية ← فعّل واختر الموسم.", "Settings → Seasonal Modes → turn on and choose the season.") + B.crumbs([A("الإعدادات", "Settings"), L(th.group("seasonal")["name"], lang)], lang)),
                   (A("رسالة الترحيب", "Greeting"), A("اكتب سطرًا قصيرًا أو اترك النص الافتراضي للموسم.", "Write a short line or keep the season's default.")),
                   (A("أضف العدّاد", "Add the countdown"), A('من «إضافة قسم» ← عدّاد العرض، واكتب وقت انتهاء العرض. <a href="s-countdown.html">التفاصيل</a>.', 'Add section → Offer countdown, and set the end time. <a href="s-countdown.html">Details</a>.')),
                   (A("صورة الغلاف", "Cover image"), A("ارفع صورة الموسم في نفس الإعدادات لتظهر في قسم الغلاف.", "Upload the season's image in the same settings to show it in the cover section.")),
                   PUB])
        + B.note(A("بعد الموسم: أوقف «تفعيل الأوضاع الموسمية» وأخفِ العدّاد. أو أنشئ صفحة جديدة بقالب الموسم وأبقِ صفحتك الأساسية كما هي.",
                   "After the season: turn Enable Seasonal Modes off and hide the countdown. Or create a separate page from the season preset and leave your main page as it is.")), []))
    G.append(("guide-two-languages", A("صفحة بالعربية والإنجليزية", "One page, two languages"),
        A("كل لغة نسخة مستقلة من الأقسام والنصوص والصور.", "Each language has its own copy of the sections, text and images."),
        B.steps([
            (A("جهّز العربية أولًا", "Finish Arabic first"), A("القوالب الجاهزة تأتي بالنسختين، فغالبًا تعدّل النصوص فقط.", "Presets come in both languages, so you'll mostly edit text.")),
            (A("بدّل اللغة", "Switch the language"), A("من «اختر اللغة» أعلى المحرر اختر English.", "Pick English from Select language at the top of the editor.")),
            (A("الصور أيضًا", "Images too"), A("صورة الواجهة وصورة البطاقات وغيرها تُضبط لكل لغة. ارفعها مرة ثانية في الإنجليزية.", "The hero photo, card photo and others are set per language. Upload them again in English.")),
            (A("قيم الخيارات", "Option values"), A("تُعرض كما كُتبت في منتج زد. ترجمها من صفحة المنتج.", "They show as written on the Zid product. Translate them on the product page.")),
            PUB]), []))
    G.append(("guide-classic", A("الشكل الجديد أو الكلاسيكي", "New look or Classic"),
        A("نبض فيه شكلان. الجديد يكبّر المنتج ويحوّل الخيارات إلى بطاقات، والكلاسيكي أهدأ ومناسب لمنتجات بخيارات كثيرة.",
          "Nabd Landing has two looks. The new one makes the product big and turns options into cards; Classic is calmer and suits products with many options."),
        f'<div class="pgrid">{pcard("single", ("الجديد", "New look"), "single", ("واجهة كبيرة، بطاقات مصوّرة، شريط شراء عائم.", "Big hero, picture cards, floating purchase bar."))}'
        f'{pcard("single-classic", ("الكلاسيكي", "Classic"), "single-classic", ("صورة بجانب الطلب، أزرار نصية، شريط شراء بعرض الشاشة.", "Photo beside the order form, text buttons, full-width purchase bar."))}</div>'
        + f'<div class="tw"><table class="st"><thead><tr><th>{A("الإعداد", "Setting")}</th><th>{A("الجديد", "New look")}</th><th>{A("الكلاسيكي", "Classic")}</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
            (A("المنتج والطلب ← التصميم", "Product and order → Layout"), A("عرض بصري كبير", "Showcase"), A("كلاسيكي", "Classic")),
            (A("المنتج والطلب ← شكل الخيارات", "Product and order → Option style"), A("بطاقات مصوّرة", "Picture cards"), A("أزرار صغيرة", "Chips")),
            (A("آراء العملاء ← التصميم", "Testimonials → Layout"), A("رأي مع أرقام", "Quote with figures"), A("رأي واحد في الوسط", "One centred quote")),
            (A("رأس الصفحة ← دمج الرأس مع الواجهة", "Header → Blend into the hero"), A("مفعّل", "On"), A("متوقف", "Off")),
            (A("الإعدادات ← شكل شريط الشراء", "Settings → Purchase bar style"), A("عائم", "Floating pill"), A("بعرض الشاشة", "Full-width bar")),
        ]) + "</tbody></table></div>"
        + B.note(A("الأقسام الجديدة (الواجهة الكبيرة، ملف المنتج، اللوحة المرقّمة) تعمل مع الشكلين.", "The new sections (hero, product profile, mosaic) work with both looks.")), []))
    for slug, title, lead, body, toc in G:
        P.append(B.Page(slug, title, lead, body, group="guides", file=f"guides/{slug[6:]}.md", toc=toc))

    # ---------------------------------------------------------------- design (global settings)
    def gpage(slug, gids, title, file, extra=""):
        body, toc = "", []
        for gid in gids:
            g = th.group(gid)
            gname = L(g["name"], lang)
            body += B.h2(gname, gid) + "<p>" + e(L(C.GLOBAL[gid], lang)) + "</p>" + B.table(g["settings"], lang)
            toc.append((gid, gname))
        pre = B.steps([OPEN, (A("افتح الإعدادات", "Open settings"), A("أيقونة الترس أعلى لوحة الأقسام.", "The gear icon above the sections panel.") + B.crumbs([A("الإعدادات", "Settings"), title], lang)), PUB])
        return B.Page(slug, title, A("إعدادات تنطبق على الصفحة كلها.", "Settings that apply to the whole page."), pre + extra + body, group="design", file=file, toc=toc)

    P.append(gpage("look", ["font", "theme"], A("الخط والألوان", "Font and colours"), "04-look.md"))
    P.append(gpage("seasons", ["seasonal"], A("المواسم السعودية", "Saudi seasons"), "05-seasons.md",
                   shot("preset-season-nationalday", A("الصفحة في وضع اليوم الوطني.", "The page in National Day mode."), "preview — national day")
                   + B.note(A('للخطوات الكاملة: <a href="guide-season.html">حملة موسمية في 5 دقائق</a>.', 'Full walkthrough: <a href="guide-season.html">A seasonal campaign in 5 minutes</a>.'))))
    P.append(gpage("components", ["components", "seo", "custom"], A("شريط الشراء وواتساب والمشاركة", "Purchase bar, WhatsApp and sharing"), "06-tools.md",
                   shot("mobile-single", A("شريط الشراء العائم على الجوال.", "The floating purchase bar on mobile."), "mobile")
                   + B.note(A("اكتب رقم واتساب بالصيغة الدولية بدون + أو صفر في البداية، مثل 9665XXXXXXXX.", "Enter the WhatsApp number in international format without + or a leading zero, such as 9665XXXXXXXX."))))

    # ---------------------------------------------------------------- sections
    idx = ""
    for gkey, gname, ids in C.SECTION_GROUPS:
        idx += B.h2(L(gname, lang), gkey) + '<div class="slist">'
        for sid in ids:
            idx += f'<a href="s-{sid}.html"><b>{e(L(th.sections[sid]["name"], lang))}</b><span>{e(L(C.SECTIONS[sid], lang))}</span></a>'
        idx += "</div>"
    P.append(B.Page("sections", A("أقسام الصفحة", "Page sections"),
        A(f"{len(th.sections)} قسمًا تبني بها صفحتك. لكل قسم صفحة بصورة وخطوات وكل حقوله.",
          f"{len(th.sections)} sections to build your page. Each has a page with a picture, steps and every field."),
        idx, group="sections", file="07-sections/README.md", toc=[(g, L(n, lang)) for g, n, _ in C.SECTION_GROUPS]))
    for gkey, gname, ids in C.SECTION_GROUPS:
        for sid in ids:
            s = th.sections[sid]
            name = L(s["name"], lang)
            body = ""
            if (PIC / f"sec-{sid}-{lang}.jpg").exists():
                body += shot(f"sec-{sid}", t("preview_shot", lang), name)
            if sid in ("product", "testimonials") and (PIC / f"sec-{sid}-classic-{lang}.jpg").exists():
                body += shot(f"sec-{sid}-classic", A("بالشكل الكلاسيكي.", "In the Classic look."), name + " · classic")
            body += B.h2(t("steps", lang), "steps") + B.steps([
                OPEN,
                (A("افتح القسم", "Open the section"), A(f"تحت «محتوى الصفحة» اضغط القلم بجانب «{name}». إن لم يكن موجودًا: «إضافة قسم» ← «{name}».",
                                                        f"Under Page content, click the pencil next to {name}. Not there? Add section → {name}.")),
                (A("عدّل الحقول", "Fill in the fields"), A("كل حقل موضّح في الجدول أدناه. التغيير يظهر فورًا في المعاينة.", "Every field is described below. Changes show right away in the preview.")),
                PUB])
            if sid in C.TIPS:
                body += B.note(e(L(C.TIPS[sid], lang)))
            body += B.h2(t("settings", lang), "settings") + B.table(s.get("settings", []), lang)
            P.append(B.Page(f"s-{sid}", name, e(L(C.SECTIONS[sid], lang)), body, group=f"sec:{gkey}", file=f"07-sections/{sid}.md",
                            toc=[("steps", t("steps", lang)), ("settings", t("settings", lang))]))

    # ---------------------------------------------------------------- help
    def where(k):
        if k in th.sections:
            return f'<a href="s-{k}.html">{e(L(th.sections[k]["name"], lang))}</a>'
        return f'<a href="{"seasons" if k == "seasons" else "components"}.html">{e(A("المواسم", "Seasons") if k == "seasons" else A("المشاركة", "Sharing"))}</a>'
    rows = "".join(f'<tr><td>{where(k)}</td><td>{e(L(f, lang))}</td><td><code class="ltr">{e(sz)}</code></td></tr>' for k, f, sz in C.IMAGE_SIZES)
    P.append(B.Page("image-sizes", A("مقاسات الصور", "Image sizes"),
        A("المقاس الموصى به لكل صورة. استخدم JPG أو WebP وأبقِ الصور الكبيرة أقل من 500 كيلوبايت.", "The recommended size for each image. Use JPG or WebP and keep large images under 500 KB."),
        f'<div class="tw"><table class="st sizes"><thead><tr><th>{A("القسم", "Section")}</th><th>{A("الحقل", "Field")}</th><th>{A("المقاس", "Size")}</th></tr></thead><tbody>{rows}</tbody></table></div>',
        group="help", file="08-image-sizes.md"))
    faq = "".join(f'<details class="fq"><summary>{e(qa if lang == "ar" else qe)}</summary><p>{e(aa if lang == "ar" else ae)}</p></details>' for qa, qe, aa, ae in C.FAQ)
    P.append(B.Page("faq", A("الأسئلة الشائعة", "FAQ"), A("أكثر ما يسأل عنه التجار.", "What merchants ask most."), faq, group="help", file="09-faq.md"))
    P.append(B.Page("support", A("الدعم", "Support"),
        A("أرسل رابط صفحتك وصورة من الشاشة، ونرد خلال ساعات العمل. الدعم يشمل القالب وإعداداته؛ الدفع والشحن والباقات من دعم زد.",
          "Send your page link and a screenshot; we reply during working hours. Support covers the theme and its settings; payments, shipping and plans go to Zid support."),
        f'<pre class="term ltr"><span class="grn">$</span> whatsapp --support\nnumber   <a href="{B.wa_href("../")}">+{B.C.SUPPORT["whatsapp"]}</a>\nemail    <a href="mailto:{B.C.SUPPORT["email"]}">{B.C.SUPPORT["email"]}</a>\nhours    {e(L(B.C.SUPPORT["hours"], "en"))}\nlangs    ar, en</pre>',
        group="help", file="support.md"))
    P.append(B.Page("changelog", A("سجل التحديثات والتراخيص", "Changelog & licences"), "",
        B.h2(A("الإصدارات", "Releases"), "rel") + f'<pre class="term ltr">v{th.version}  2026-12  {A("الإصدار الأول: الشكل الجديد افتراضيًا، 3 قوالب كلاسيكية، 13 موسمًا", "first release: new look by default, 3 Classic presets, 13 seasons")}</pre>'
        + B.h2(A("التراخيص", "Licences"), "lic")
        + "<p>" + A("نبض · صفحة هبوط من تصميم وتطوير Eunas.J، مكتوب من الصفر لمنصة زد. الخطوط: IBM Plex Sans Arabic وAmiri وInter برخصة SIL Open Font License.",
                    "Nabd Landing is designed and built by Eunas.J, written from scratch for Zid. Fonts: IBM Plex Sans Arabic, Amiri and Inter under the SIL Open Font License.") + "</p>",
        group="help", file="changelog.md"))
    return P


NAV = [
    ("start", ("البداية", "Get started"), ["install", "editor", "presets"]),
    ("guides", ("أدلة عملية", "How-to guides"), ["guide-first-page", "guide-picture-cards", "guide-stage-photo", "guide-season", "guide-two-languages", "guide-classic"]),
    ("design", ("الإعدادات العامة", "Global settings"), ["look", "seasons", "components"]),
]


def sidebar(pages, cur, lang):
    L, e = B.L, B.e
    by = {p.slug: p for p in pages}
    out = [f'<div class="root ltr">~/guides/{SLUG}</div>']

    def det(title, slugs, open_):
        links = "".join(f'<a href="{s}.html"{" class=on" if s == cur.slug else ""}>{e(by[s].title)}</a>' for s in slugs)
        return f'<details{" open" if open_ else ""}><summary>{e(title)}</summary>{links}</details>'
    for _, name, slugs in NAV:
        out.append(det(L(name, lang), slugs, cur.slug in slugs or cur.slug == "index"))
    out.append(det(L(("أقسام الصفحة", "Page sections"), lang), ["sections"], cur.slug == "sections"))
    for gkey, gname, ids in C.SECTION_GROUPS:
        slugs = [f"s-{i}" for i in ids]
        out.append(det("· " + L(gname, lang), slugs, cur.slug in slugs))
    out.append(det(L(("مساعدة", "Help"), lang), ["image-sizes", "faq", "support", "changelog"], cur.group == "help" or cur.slug == "index"))
    return "".join(out)


def render_page(p, pages, lang, i, th):
    e, t = B.e, B.t
    prev = pages[i - 1] if i > 0 else None
    nxt = pages[i + 1] if i + 1 < len(pages) else None
    pager = '<div class="pager">'
    pager += f'<a href="{prev.slug}.html"><small>{t("prev", lang)}</small><b>{e(prev.title)}</b></a>' if prev else "<span></span>"
    pager += f'<a href="{nxt.slug}.html"><small>{t("next", lang)}</small><b>{e(nxt.title)}</b></a>' if nxt else "<span></span>"
    pager += "</div>"
    toc = "".join(f'<a href="#{a}">{e(n)}</a>' for a, n in p.toc)
    lead = f'<p class="lead">{p.lead}</p>' if p.lead else ""
    body = f"""<main class="wrap doc">
<aside class="side">{sidebar(pages, p, lang)}</aside>
<article class="art">
  <div class="path ltr"><a href="../index.html">~/guides</a> / <a href="index.html">{SLUG}</a> / <span class="amb">{e(p.file)}</span></div>
  <h1>{e(p.title)}</h1>
  <div class="meta ltr">nabd-landing v{th.version} · updated 2026-12</div>
  {lead}
  {p.body}
  {pager}
  <div class="help"><span>{t("didnt", lang)}</span><a class="wa" href="{B.wa_href('../')}"><svg><use href="#wa"/></svg>{t("ask", lang)}</a></div>
</article>
<aside class="toc">{('<div class="t ltr">' + t("toc", lang) + "</div>" + toc) if toc else ""}<div class="ver ltr">nabd-landing v{th.version}<br>landing page for zid</div></aside>
</main>"""
    return B.shell(lang, f"{p.title} · {B.L(C.THEME['name'], lang)} · Eunas.J", body, "../", f"../../{B.OTHER[lang]}/{SLUG}/{p.slug}.html",
                   re.sub("<[^>]+>", "", p.lead)[:160], theme=SLUG)


def render_index(pages, lang, th):
    A = lambda ar, en: ar if lang == "ar" else en  # noqa: E731
    e, L = B.e, B.L
    by = {p.slug: p for p in pages}
    q = [("01-install", "install"), ("03-presets", "presets"), ("guides/first-page", "guide-first-page"), ("guides/picture-cards", "guide-picture-cards"),
         ("guides/stage-photo", "guide-stage-photo"), ("guides/season", "guide-season"), ("07-sections", "sections"), ("08-image-sizes", "image-sizes")]
    cards = "".join(f'<a class="q" href="{s}.html"><code class="ltr">{c}</code><b>{e(by[s].title)}</b><span>{re.sub("<[^>]+>", "", by[s].lead)[:120]}</span><i>cat →</i></a>' for c, s in q)
    body = f"""<main class="wrap">
<section class="hero">
  <div>
    <div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~/guides$</span> cd {SLUG} &amp;&amp; cat README</div>
    <h1>{A("دليل <em>نبض</em> لصفحات الهبوط", "The <em>Nabd Landing</em> guide")}</h1>
    <p>{e(L(C.THEME["tag"], lang))} {A("هنا كل إعداد في المحرر، وأدلة عملية لأول صفحة ولحملات المواسم.", "Every editor setting is here, plus how-to guides for your first page and seasonal campaigns.")}</p>
    <div class="btns"><a class="btn solid" href="install.html">{A("ابدأ من التثبيت", "Start with install")} →</a><a class="btn" href="{C.THEME["store_theme"]}">{A("قالب نبض للمتجر", "Nabd store theme")}</a></div>
  </div>
  <img class="heroimg" src="../../assets/landing/preset-single-{lang}.jpg" alt="">
</section>
<div class="sh"><div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~/guides/{SLUG}$</span> quickstart</div></div>
<div class="qs">{cards}</div>
</main>"""
    return B.shell(lang, f"{L(C.THEME['name'], lang)} · {A('دليل صفحة الهبوط', 'Landing page guide')} · Eunas.J", body, "../",
                   f"../../{B.OTHER[lang]}/{SLUG}/index.html", L(C.THEME["tag"], lang), theme=SLUG)


def build(out: Path, theme: Path):
    th = LTheme(theme)
    missing = [i for _, _, ids in C.SECTION_GROUPS for i in ids if i not in th.sections]
    extra = [s for s in th.sections if s not in {i for _, _, ids in C.SECTION_GROUPS for i in ids}]
    if missing or extra:
        raise SystemExit(f"landing section mismatch: missing={missing} undocumented={extra}")
    import_pictures(theme)
    import shutil
    shutil.copytree(PIC, out / "assets" / "landing", dirs_exist_ok=True)
    count = 0
    for lang in B.LANGS:
        P = pages(th, lang)
        d = out / lang / SLUG
        d.mkdir(parents=True, exist_ok=True)
        for i, p in enumerate(P):
            (d / f"{p.slug}.html").write_text(render_page(p, P, lang, i, th))
            count += 1
        (d / "index.html").write_text(render_index(P, lang, th))
        sj = out / lang / "search.json"
        items = json.loads(sj.read_text()) if sj.exists() else []
        for p in P:
            text = re.sub(r"\s+", " ", B.html.unescape(re.sub(r"<[^>]+>", " ", p.lead + " " + p.body))).strip()
            items.append({"t": f"{p.title} · {B.L(C.THEME['name'], lang)}", "u": f"{SLUG}/{p.slug}.html", "x": text[:4000]})
        sj.write_text(json.dumps(items, ensure_ascii=False))
    return count
