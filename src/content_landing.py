# -*- coding: utf-8 -*-
"""Hand-written copy for the Nabd Landing guide. Settings tables come from the
theme schemas at build time (themes/nabd-landing); this file holds what a
schema cannot say: what each part is for, when to use it, how-to guides."""

THEME = {
    "key": "nabd-landing",
    "version": "1.0",
    "name": {"ar": "نبض · صفحة هبوط", "en": "Nabd Landing"},
    "tag": {
        "ar": "صفحة هبوط لمنتج واحد بتصميم نبض: واجهة كبيرة للمنتج، بطاقات مصوّرة للأحجام، 19 قالبًا جاهزًا منها 13 موسمًا سعوديًا.",
        "en": "A single-product landing page in the Nabd design: a big product hero, picture cards for sizes, and 19 presets including 13 Saudi seasons.",
    },
    "store_theme": "../nabd/index.html",
}

# key, (ar, en) name, image file stem, (ar, en) description, group
PRESETS = [
    ("single", ("منتج واحد", "Single product"), "single",
     ("الافتراضي. واجهة كبيرة للمنتج، بطاقات الأحجام والطحنات، ملف المنتج، خطوات التحضير بالصور، آراء مع أرقام، أسئلة، ودعوة أخيرة.",
      "The default. Big product hero, size and grind cards, product profile, photo steps, reviews with figures, FAQ and a closing call."), "v2"),
    ("duo", ("باقة مزدوجة", "Duo pack"), "duo",
     ("لعرض منتجين معًا بسعر أفضل: جدول مقارنة بين الشراء المنفرد والباقة، وما في الباقة.",
      "Two products sold together at a better price: a table comparing single vs bundle, and what's in the pack."), "v2"),
    ("giftbox", ("صندوق هدايا", "Gift box"), "giftbox",
     ("صندوق يختار الزبون محتواه: منتقي المنتجات، ما في الصندوق، وقسم عن التغليف والإهداء.",
      "A box the customer fills: the bundle picker, what's inside, and a section on wrapping and gifting."), "v2"),
    ("single-classic", ("منتج واحد (كلاسيكي)", "Single product (Classic)"), "single-classic",
     ("الشكل الأول لنبض: صورة المنتج بجانب الطلب، أزرار نصية للخيارات، ورأي واحد في الوسط.",
      "The first Nabd look: product photo next to the order form, text buttons for options, one centred review."), "classic"),
    ("duo-classic", ("باقة مزدوجة (كلاسيكي)", "Duo pack (Classic)"), "duo-classic",
     ("الباقة المزدوجة بالشكل الكلاسيكي.", "The duo pack in the Classic look."), "classic"),
    ("giftbox-classic", ("صندوق هدايا (كلاسيكي)", "Gift box (Classic)"), "giftbox-classic",
     ("صندوق الهدايا بالشكل الكلاسيكي.", "The gift box in the Classic look."), "classic"),
]
SEASON_PRESETS = ["ramadan", "eidfitr", "hajj", "foundingday", "flagday", "nationalday", "summer", "winter",
                  "backtoschool", "whitefriday", "payday", "weddings", "local"]

GLOBAL = {
    "font": ("خط الصفحة كلها. العناوين الكبيرة تبقى بخط نبض.", "The font for the whole page. Large headings keep the Nabd display font."),
    "theme": ("ألوان الصفحة وانحناء الزوايا وشكل الأزرار. اللون الأساسي للأزرار، ولون التمييز للسطر الملوّن في العنوان.",
              "Page colours, corner radius and button shape. Primary is for buttons; accent colours the highlighted headline line."),
    "seasonal": ("ألبس الصفحة ثوب الموسم: ألوان، شريط زخرفي، رسالة ترحيب ومؤثرات. ولكل موسم صورة غلاف تستبدل صورة قسم «الغلاف والدعوة الأخيرة».",
                 "Dress the page for a season: colours, an ornamental band, a greeting and effects. Each season can also have its own cover image for the Cover call to action."),
    "components": ("شريط الشراء الثابت أسفل الشاشة وزر واتساب.", "The sticky purchase bar at the bottom of the screen, and the WhatsApp button."),
    "seo": ("صورة المشاركة في واتساب ووسائل التواصل، والكلمات المفتاحية.", "The share image for WhatsApp and social apps, and keywords."),
    "custom": ("CSS إضافي للمطورين. اتركه فارغًا إن لم تكن متأكدًا.", "Extra CSS for developers. Leave it empty if you're not sure."),
}

# sidebar groups of sections
SECTION_GROUPS = [
    ("top", {"ar": "أعلى الصفحة والمنتج", "en": "Top and product"}, ["header", "hero", "product"]),
    ("story", {"ar": "عرض المنتج", "en": "Showing the product"}, ["profile", "mosaic", "features", "steps", "story", "inside", "comparison", "benefits"]),
    ("close", {"ar": "الثقة والإغلاق", "en": "Proof and closing"}, ["testimonials", "faq", "countdown", "cover", "footer"]),
]

SECTIONS = {
    "header": ("الشعار وشريط الإعلان وزر «اطلب الآن» ومبدّل اللغة. بلا قائمة متجر، حتى يبقى الزائر في الصفحة.",
               "Logo, announcement bar, an Order now button and the language switch. No store menu, so visitors stay on the page."),
    "hero": ("أول شاشة: صورة المنتج كبيرة على خلفية ملوّنة، ملاحظات تطفو حولها، عنوان بسطر ملوّن، وزر الطلب وفيه السعر. تحتها شريط حقائق قصيرة.",
             "The first screen: a large product photo on a coloured stage, notes floating around it, a headline with a coloured line, and the order button with the price in it. A row of short facts sits underneath."),
    "product": ("قلب الصفحة: معرض الصور، السعر، خيارات المنتج، الكمية، وأزرار الطلب. بشكلين: «عرض بصري كبير» مع بطاقات مصوّرة للأحجام، أو «كلاسيكي».",
                "The heart of the page: gallery, price, product options, quantity and order buttons. Two layouts: Showcase, with picture cards for sizes, or Classic."),
    "profile": ("شريط داكن يصف المنتج بمقاييس من 5 (الحلاوة، الحموضة…) ووسوم، مع صورة دائرية وتعليقات حولها.",
                "A dark band that rates the product on 5-point meters (sweetness, acidity…) with tags, a round photo and callouts around it."),
    "mosaic": ("لوحة صور مرقّمة لطريقة الاستخدام، وبطاقة أخيرة للنتيجة. مناسبة لخطوات التحضير أو قبل/بعد.",
               "A numbered photo mosaic for how to use the product, with a final result tile. Good for brew steps or before/after."),
    "features": ("ثلاثة أسباب أو أكثر، لكل منها صورة وعنوان وسطر.", "Three or more reasons, each with an image, a title and a line."),
    "steps": ("خطوات مرقّمة بالصور، أبسط من اللوحة المرقّمة.", "Numbered steps with photos, simpler than the mosaic."),
    "story": ("صورة كبيرة بجانب نص وزر. للقصة أو التغليف أو الإهداء.", "A large image next to text and a button. For your story, packaging or gifting."),
    "inside": ("ما يصل للزبون: بطاقات بعدد وعنوان ووصف.", "What the customer receives: cards with a quantity, title and description."),
    "comparison": ("جدول بعمودين، الثاني مميّز. لمقارنة الباقة بالشراء المنفرد.", "A two-column table with the second column highlighted. For bundle vs single purchase."),
    "benefits": ("شريط رفيع من نقاط قصيرة بأيقونات: الشحن، الاسترجاع، الدفع.", "A slim strip of short points with icons: shipping, returns, payment."),
    "testimonials": ("آراء العملاء. «رأي مع أرقام» يضع الآراء بجانب أرقام ورأي مميّز بصورة، و«رأي واحد في الوسط» أبسط.",
                     "Customer reviews. Quote with figures places reviews beside figures and a highlighted review with a photo; One centred quote is simpler."),
    "faq": ("أسئلة وأجوبة تُفتح بالضغط. ضع فيها ما يمنع الزائر من الطلب.", "Questions that open on tap. Answer what stops visitors from ordering."),
    "countdown": ("عدّاد تنازلي لعرض محدود مع زر. يختفي بعد انتهاء الوقت.", "A countdown for a limited offer, with a button. It hides once time runs out."),
    "cover": ("صورة عريضة بنص وزر، آخر دعوة قبل أسفل الصفحة. صورة الموسم تظهر هنا عند تفعيل موسم.",
              "A wide image with text and a button: the last call before the footer. The season's image shows here when a season is on."),
    "footer": ("سطر عن المتجر، روابط السياسات، وعلامات الدفع.", "A line about the store, policy links and payment marks."),
}

TIPS = {
    "hero": ("أفضل صورة هنا صورة المنتج وحده على خلفية سادة. اختر «لون خلفية الواجهة» قريبًا من خلفية الصورة وفعّل «دمج حواف الصورة مع الخلفية»، فتبدو الصورة جزءًا من الواجهة.",
             "The best photo here is the product alone on a plain backdrop. Pick a Hero background colour close to the photo's backdrop and turn on Blend photo edges into the background, so the photo melts into the stage."),
    "product": ("بطاقات الأحجام تعمل تلقائيًا: كل خيار تكتب له في «ملاحظات الباقات» شكل طحنة يظهر كبطاقة طحنة، وأول خيار آخر يظهر كبطاقات أحجام يكبر فيها المنتج مع الحجم. اكتب قيمة الخيار في الملاحظة كما هي في المنتج تمامًا.",
                "Size cards work on their own: any option whose values have a grind shape in Pack card notes shows as grind cards, and the first other option shows as size cards where the product grows with the size. Type each value in the note exactly as it is on the product."),
    "profile": ("خمسة مقاييس كافية. أعطِ كل مقياس كلمة قصيرة («عالية»، «خفيفة») ليقرأها الزائر بسرعة.",
                "Five meters is plenty. Give each a short word (High, Light) so visitors read it at a glance."),
    "testimonials": ("الأرقام أقنع من الصفات: «94٪ يطلبونها مرة ثانية» أقوى من «الأفضل».",
                     "Figures convince more than adjectives: “94% order again” beats “the best”."),
    "countdown": ("اكتب وقت الانتهاء بصيغة 2026-12-31T23:59. استخدم العدّاد لعروض حقيقية فقط.",
                  "Write the end time as 2026-12-31T23:59. Use it only for real offers."),
    "cover": ("استخدم صورة تُظهر المنتج في مكانه، لا صورة المنتج نفسها مرة ثالثة.", "Use a photo of the product in use, not the same product shot a third time."),
}

IMAGE_SIZES = [  # where (section key or page), field (ar, en), size
    ("header", ("الشعار", "Logo"), "PNG/SVG, 400 × 120"),
    ("hero", ("صورة المنتج", "Product photo"), "1400 × 1400"),
    ("product", ("صور المنتج (من منتجك في زد)", "Product images (from your Zid product)"), "1200 × 1200"),
    ("product", ("صورة البطاقات المصوّرة", "Picture card photo"), "800 × 800"),
    ("profile", ("الصورة", "Image"), "1000 × 1000"),
    ("mosaic", ("صورة كل مربع", "Tile image"), "1000 × 1250"),
    ("mosaic", ("صورة النتيجة", "Result tile image"), "1000 × 1000"),
    ("features", ("صورة كل سبب", "Item image"), "1000 × 1000"),
    ("steps", ("صورة كل خطوة", "Step image"), "1000 × 750"),
    ("story", ("الصورة", "Image"), "1200 × 1200"),
    ("testimonials", ("صورة الرأي المميّز", "Highlighted review photo"), "800 × 800"),
    ("cover", ("صورة الغلاف (كمبيوتر)", "Cover image (desktop)"), "2400 × 1000"),
    ("cover", ("صورة الغلاف (جوال)", "Cover image (mobile)"), "828 × 1400"),
    ("seasons", ("صورة غلاف الموسم", "Season cover image"), "2400 × 1000 / 828 × 1400"),
    ("seo", ("صورة المشاركة", "Share image"), "1200 × 630"),
]

FAQ = [
    ("هل أحتاج قالب نبض للمتجر حتى أستخدم صفحة الهبوط؟", "Do I need the Nabd store theme to use the landing page?",
     "لا. صفحة الهبوط مستقلة وتعمل مع أي قالب متجر. لكنها بنفس تصميم نبض، فإن كان متجرك على نبض تبدو الصفحة جزءًا منه.",
     "No. The landing page stands alone and works with any store theme. It shares Nabd's design, so on a Nabd store it feels like part of it."),
    ("لماذا لا أرى صفحات الهبوط في لوحتي؟", "Why don't I see landing pages in my dashboard?",
     "صفحات الهبوط متاحة في باقات زد التي تشملها. راجع باقتك أو تواصل مع دعم زد.",
     "Landing pages are available on Zid plans that include them. Check your plan or ask Zid support."),
    ("البطاقات المصوّرة لا تظهر، أرى أزرارًا نصية.", "I see text buttons, not picture cards.",
     "تأكد أن «شكل الخيارات» في قسم المنتج على «بطاقات مصوّرة»، وأن قيم الخيار في «ملاحظات الباقات» مكتوبة كما في المنتج حرفيًا (مثل «250 غ»).",
     "Check that Option style in Product and order is Picture cards, and that the values in Pack card notes match the product exactly (for example “250 g”)."),
    ("صورة المنتج في الواجهة تظهر داخل مربع.", "The hero photo shows inside a box.",
     "خلفية الصورة تختلف عن لون الواجهة. غيّر «لون خلفية الواجهة» ليطابق خلفية صورتك، أو استخدم صورة بخلفية فاتحة سادة وفعّل «دمج حواف الصورة مع الخلفية».",
     "The photo's backdrop differs from the stage colour. Set Hero background colour to match your photo, or use a photo on a plain light backdrop with Blend photo edges into the background on."),
    ("الصفحة الإنجليزية فارغة أو بنص عربي.", "The English page is empty or shows Arabic text.",
     "كل لغة لها إعداداتها، والصور أيضًا. بدّل اللغة أعلى المحرر إلى English وعدّل النصوص والصور هناك.",
     "Each language has its own settings, images included. Switch the language at the top of the editor to English and edit text and images there."),
    ("قيم الخيارات بالعربية في الصفحة الإنجليزية.", "Option values show in Arabic on the English page.",
     "زد يعرض قيم الخيارات كما كُتبت في المنتج. أضف الترجمة من صفحة المنتج في زد، وأضف الكتابتين في «ملاحظات الباقات».",
     "Zid shows option values as written on the product. Add translations on the Zid product page, and add both spellings to Pack card notes."),
    ("كيف أرجع للشكل الكلاسيكي؟", "How do I go back to the Classic look?",
     "طبّق أحد القوالب الكلاسيكية، أو غيّر «التصميم» في قسم المنتج إلى «كلاسيكي» و«التصميم» في الآراء إلى «رأي واحد في الوسط».",
     "Apply a Classic preset, or set Layout in Product and order to Classic and Layout in Testimonials to One centred quote."),
    ("هل أستطيع إنشاء أكثر من صفحة هبوط؟", "Can I make more than one landing page?",
     "نعم. كل صفحة لمنتج واحد ولها إعداداتها، فتستطيع صفحة لكل منتج أو لكل حملة.",
     "Yes. Each page is for one product and has its own settings, so you can have one per product or per campaign."),
]
