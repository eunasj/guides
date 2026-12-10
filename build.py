#!/usr/bin/env python3
"""Build the Eunas.J theme guides (static, bilingual, no dependencies).

    python3 build.py [--theme /path/to/nabd-theme]

Reads the theme's schema files so every editor setting is documented with its
real Arabic and English label, hint, options and default. Hand-written copy
lives in src/content_nabd.py. Output goes to docs/ (served by GitHub Pages).
"""
import argparse, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import content_nabd as C  # noqa: E402

OUT = ROOT / "docs"
SITE = "https://eunasj.github.io/guides"
PORTFOLIO = "https://eunasj.github.io/"
LANGS = ("ar", "en")
OTHER = {"ar": "en", "en": "ar"}

T = {  # interface strings
    "home_link": ("→ الموقع الشخصي", "← eunasj.github.io"),
    "search": ("ابحث في الدليل…", "search the guide…"),
    "support": ("الدعم", "Support"),
    "steps": ("الخطوات", "Steps"),
    "settings": ("الإعدادات", "Settings"),
    "setting": ("الإعداد في المحرر", "Editor setting"),
    "type": ("النوع", "Type"),
    "details": ("التفاصيل", "Details"),
    "default": ("الافتراضي", "Default"),
    "options": ("الخيارات", "Options"),
    "range": ("المدى", "Range"),
    "prev": ("→ السابق", "← prev"),
    "next": ("التالي ←", "next →"),
    "didnt": ("لم تجد ما تبحث عنه؟", "Didn't find it?"),
    "ask": ("اسألنا على واتساب", "Ask us on WhatsApp"),
    "on": ("مفعّل", "On"), "off": ("متوقف", "Off"),
    "editor": ("محرر القالب", "Theme editor"),
    "editor_shot": ("لوحة الإعدادات في محرر زد", "The settings panel in the Zid editor"),
    "preview_shot": ("شكل القسم في المتجر", "How the section looks in the store"),
    "item": ("كل عنصر يحتوي على", "Each item has"),
    "max_items": ("حتى {n} عناصر", "up to {n} items"),
    "on_home": ("موجود في الصفحة الرئيسية الافتراضية", "On the default home page"),
    "not_home": ("أضفه من «إضافة قسم»", "Add it with Add section"),
    "toc": ('$ grep "^##"', '$ grep "^##"'),
    "updated": ("آخر تحديث", "updated"),
    "changelog": ("سجل التحديثات", "Changelog"),
    "licences": ("التراخيص", "Licences"),
    "no_results": ("لا نتائج", "no results"),
}
TYPE = {
    "text": ("نص", "Text"), "textarea": ("نص طويل", "Long text"), "image": ("صورة", "Image"),
    "url": ("رابط", "Link"), "checkbox": ("تشغيل/إيقاف", "On/off"), "select": ("قائمة اختيار", "Dropdown"),
    "list": ("قائمة عناصر", "Item list"), "range": ("شريط تمرير", "Slider"), "color": ("لون", "Colour"),
    "products": ("منتجات", "Products"), "number": ("رقم", "Number"), "video": ("فيديو", "Video"),
    "category": ("تصنيف", "Category"),
}

def t(key, lang):
    return T[key][0 if lang == "ar" else 1]

def L(pair, lang):
    """pair is (ar, en) tuple or {'ar','en'} dict."""
    if isinstance(pair, dict):
        return pair.get(lang) or pair.get("en") or ""
    return pair[0 if lang == "ar" else 1]

def e(s):
    return html.escape(str(s), quote=True)

# ------------------------------------------------------------------ schema
class Theme:
    def __init__(self, path: Path):
        self.path = path
        self.layout = json.loads((path / "layout.schema.json").read_text())
        self.header = json.loads((path / "header.schema.json").read_text())
        self.footer = json.loads((path / "footer.schema.json").read_text())
        self.sections = {}
        for f in sorted((path / "sections").glob("*.schema.json")):
            self.sections[f.name[:-len(".schema.json")]] = json.loads(f.read_text())
        home = json.loads((path / "templates" / "home.json").read_text())
        self.home = [c["template"].split("/")[-1][:-6] for c in home["components"]["ar"]]

    def group(self, gid):
        return next(g for g in self.layout["groups"] if g["id"] == gid)

# ------------------------------------------------------------------ settings table
def opt_label(s, value, lang):
    for o in s.get("options", []):
        if str(o.get("value")) == str(value):
            return L(o["label"], lang)
    return str(value)

def detail_cell(s, lang):
    bits = []
    if s.get("info"):
        bits.append(e(L(s["info"], lang)))
    if s.get("description") and isinstance(s["description"], dict):
        bits.append(e(L(s["description"], lang)))
    ty = s["type"]
    if ty == "select" and s.get("options"):
        opts = " · ".join(e(L(o["label"], lang)) for o in s["options"])
        bits.append(f'<span class="dim">{t("options", lang)}:</span> {opts}')
    if ty == "range" and "min" in s:
        unit = s.get("unit", "")
        bits.append(f'<span class="dim">{t("range", lang)}:</span> <code class="ltr">{s["min"]}–{s["max"]}{e(unit)}</code>')
    if ty == "list" and s.get("max_items"):
        bits.append(e(t("max_items", lang).format(n=s["max_items"])))
    d = s.get("default")
    if d not in (None, "", []):
        if ty == "checkbox":
            dv = t("on", lang) if d else t("off", lang)
        elif ty == "select":
            dv = e(opt_label(s, d, lang))
        elif ty == "color":
            dv = f'<span class="sw" style="background:{e(d)}"></span><code class="ltr">{e(d)}</code>'
        elif isinstance(d, (list, dict)):
            dv = None
        else:
            sd = str(d)
            dv = f'<code class="dv">{e(sd[:70] + ("…" if len(sd) > 70 else ""))}</code>'
        if dv:
            bits.append(f'<span class="dim">{t("default", lang)}:</span> {dv}')
    return "<br>".join(bits) or '<span class="dim">—</span>'

def rows(settings, lang, sub=False):
    out = []
    for s in settings:
        if s.get("type") is None:
            continue
        name = e(L(s["label"], lang))
        ty = L(TYPE.get(s["type"], (s["type"], s["type"])), lang)
        cls = ' class="sub"' if sub else ""
        out.append(f'<tr{cls}><td>{"↳ " if sub else ""}{name}</td><td class="ty">{e(ty)}</td><td>{detail_cell(s, lang)}</td></tr>')
        if s["type"] == "list" and s.get("settings"):
            out.append(f'<tr class="subh"><td colspan="3">{t("item", lang)}:</td></tr>')
            out.extend(rows(s["settings"], lang, sub=True))
    return out

def table(settings, lang):
    head = f'<thead><tr><th>{t("setting", lang)}</th><th>{t("type", lang)}</th><th>{t("details", lang)}</th></tr></thead>'
    return f'<div class="tw"><table class="st">{head}<tbody>{"".join(rows(settings, lang))}</tbody></table></div>'

# ------------------------------------------------------------------ building blocks
def shot(src, cap, bar, lang):
    return (f'<figure class="shot"><div class="tb ltr"><i></i><i></i><i></i>&nbsp; {e(bar)}</div>'
            f'<a href="{src}" target="_blank" rel="noopener"><img loading="lazy" src="{src}" alt="{e(cap)}"></a>'
            f'<figcaption>{e(cap)}</figcaption></figure>')

def crumbs(parts, lang):
    arrow = '<i>←</i>' if lang == "ar" else '<i>→</i>'
    return '<div class="crumbs">' + arrow.join(f"<span>{e(p)}</span>" for p in parts) + "</div>"

def steps(items):
    lis = []
    for title, body in items:
        lis.append(f"<li><b>{title}</b>{body}</li>")
    return '<ol class="steps">' + "".join(lis) + "</ol>"

def note(text, label="tip:"):
    return f'<div class="note"><b class="ltr">{label}</b><span>{text}</span></div>'

def h2(text, anchor):
    return f'<h2 id="{anchor}">{e(text)}</h2>'

OPEN_EDITOR = {
    "ar": ("افتح محرر القالب", "من لوحة زد: المتجر الإلكتروني ← القوالب ← «تخصيص» على قالب نبض."),
    "en": ("Open the theme editor", "In the Zid dashboard: Online store → Themes → Customize on Nabd."),
}
PUBLISH = {
    "ar": ("انشر", "عاين النتيجة على الكمبيوتر والجوال من أزرار المعاينة أعلى المحرر، ثم اضغط «نشر». التعديلات مسودة حتى تنشر."),
    "en": ("Publish", "Check the result on desktop and mobile with the preview buttons at the top, then click Publish. Changes stay a draft until you publish."),
}

# ------------------------------------------------------------------ page model
class Page:
    def __init__(self, slug, title, lead="", body="", group=None, file=None, toc=None):
        self.slug, self.title, self.lead, self.body, self.group = slug, title, lead, body, group
        self.file = file or f"{slug}.md"
        self.toc = toc or []

def build_pages(th: Theme, lang):
    P = []
    A = lambda ar, en: ar if lang == "ar" else en  # noqa: E731
    img = f"../../assets/editor/{lang}"
    pic = "../../assets/img"

    # ---------- start
    P.append(Page("install", A("التثبيت والتفعيل", "Install & activate"),
        A("ثبّت نبض من متجر قوالب زد، عاينه على بيانات متجرك، ثم فعّله.",
          "Install Nabd from the Zid theme store, preview it with your store's data, then make it live."),
        steps([
            (A("اشترِ القالب", "Get the theme"), A("من لوحة زد افتح متجر القوالب، ابحث عن «نبض» واضغط شراء أو تثبيت.", "In the Zid dashboard open the theme store, find Nabd and buy or install it.")),
            (A("افتح قائمة قوالبك", "Open your themes"), A("المتجر الإلكتروني ← القوالب. يظهر نبض في قائمة القوالب غير المفعّلة.", "Online store → Themes. Nabd appears in your list of inactive themes.") + crumbs([A("المتجر الإلكتروني", "Online store"), A("القوالب", "Themes")], lang)),
            (A("خصّص قبل التفعيل", "Customise before going live"), A("اضغط «تخصيص» لفتح المحرر. كل ما تعدّله يبقى على نبض فقط ولا يراه زوارك حتى تفعّله.", "Click Customize to open the editor. Your edits stay on Nabd and visitors don't see them until you activate it.")),
            (A("اختر متجرًا جاهزًا (اختياري)", "Pick a preset (optional)"), A('من رابط «معاينة القوالب» أعلى الأقسام. التفاصيل في <a href="presets.html">المتاجر الجاهزة</a>.', 'From the Preview presets link above the sections. See <a href="presets.html">Presets</a>.')),
            (A("فعّل القالب", "Activate"), A("ارجع إلى قائمة القوالب وفعّل نبض. يمكنك العودة لقالبك السابق في أي وقت من نفس القائمة.", "Go back to the themes list and activate Nabd. You can switch back to your old theme from the same list at any time.")),
        ]) + note(A("قبل التفعيل افتح «المزيد ⋮ ← معاينة» في المحرر لتجرب المتجر كاملًا كزائر.",
                    "Before activating, use More ⋮ → Preview in the editor to browse the full store as a visitor.")),
        group="start", file="01-install.md"))

    tour = (shot(f"{img}/sec-hero.jpg", A("محرر القالب: الأقسام في جهة والمعاينة الحية في الجهة الأخرى.", "The theme editor: sections on one side, the live preview on the other."), "theme-editor", lang)
        + h2(A("الشريط العلوي", "The top bar"), "top")
        + f'<div class="tw"><table class="st"><thead><tr><th>{A("العنصر", "Control")}</th><th colspan="2">{A("ماذا يفعل", "What it does")}</th></tr></thead><tbody>'
        + "".join(f"<tr><td>{a}</td><td colspan=2>{b}</td></tr>" for a, b in [
            (A("اختر الصفحة", "Select page"), A("الصفحة التي تعدّلها: الصفحة الرئيسية أو صفحات هبوط المنتجات.", "The page you're editing: Home page or Product landing pages.")),
            (A("اختر اللغة", "Select language"), A("المحتوى منفصل لكل لغة. بدّل هنا لتعديل النسخة الإنجليزية.", "Content is separate per language. Switch here to edit the English version.")),
            (A("سطح المكتب / الجوال", "Desktop / Mobile"), A("حجم المعاينة.", "The preview size.")),
            (A("توسيع", "Expand"), A("معاينة بملء الشاشة.", "Full-screen preview.")),
            (A("المزيد ⋮", "More ⋮"), A("تصدير الإعدادات إلى ملف، استيرادها، أو معاينة المتجر في نافذة جديدة.", "Export settings to a file, import them, or preview the store in a new tab.")),
            (A("سجل التعديلات", "History"), A("النسخ المنشورة سابقًا، مع العرض والاستعادة.", "Previously published versions, with view and restore.")),
            (A("نشر", "Publish"), A("ينشر تعديلاتك للزوار.", "Makes your edits live.")),
        ]) + "</tbody></table></div>"
        + shot(f"{img}/ui-page-select.jpg", A("اختيار الصفحة التي تعدّلها.", "Choosing the page to edit."), "select page", lang)
        + shot(f"{img}/ui-top-more.jpg", A("قائمة المزيد: تصدير، استيراد، معاينة.", "The More menu: Export, Import, Preview."), "more", lang)
        + h2(A("لوحة الأقسام", "The sections panel"), "panel")
        + "<p>" + A("اللوحة الجانبية فيها ثلاث مجموعات: أعلى الصفحة (5 أقسام ثابتة)، محتوى الصفحة (الأقسام التي ترتبها بنفسك)، وأسفل الصفحة (4 أقسام ثابتة). أيقونة الترس تفتح إعدادات القالب العامة.",
                    "The side panel has three groups: Header (5 fixed parts), Page content (sections you arrange) and Footer (4 fixed parts). The gear icon opens the theme's global settings.") + "</p>"
        + shot(f"{img}/settings-index.jpg", A("إعدادات القالب العامة من أيقونة الترس.", "Global theme settings from the gear icon."), "settings", lang)
        + h2(A("المعاينة على الجوال", "Mobile preview"), "mobile")
        + shot(f"{img}/ui-mobile.jpg", A("معاينة الجوال مع الشريط السفلي الثابت.", "Mobile preview with the fixed bottom bar."), "mobile", lang)
        + h2(A("سجل التعديلات", "History"), "history")
        + "<p>" + A("كل نشر يحفظ نسخة. افتح «سجل التعديلات»، اضغط «عرض» على أي نسخة لمعاينتها، ثم «استعادة» للرجوع إليها.",
                    "Every publish saves a version. Open History, click View on a version to preview it, then Restore to go back to it.") + "</p>"
        + shot(f"{img}/ui-history.jpg", A("قائمة النسخ المنشورة.", "The list of published versions."), "history", lang))
    P.append(Page("editor", A("جولة في محرر القالب", "Tour of the theme editor"),
        A("كل تخصيص لنبض يتم من محرر قوالب زد. هذه الصفحة تشرح أجزاءه.", "Every Nabd customisation happens in the Zid theme editor. This page explains its parts."),
        tour, group="start", file="02-editor.md",
        toc=[("top", A("الشريط العلوي", "The top bar")), ("panel", A("لوحة الأقسام", "The sections panel")), ("mobile", A("المعاينة على الجوال", "Mobile preview")), ("history", A("سجل التعديلات", "History"))]))

    manage = (h2(A("إضافة قسم", "Add a section"), "add")
        + steps([
            OPEN_EDITOR[lang],
            (A("اضغط «إضافة قسم»", "Click Add section"), A("أسفل قائمة «محتوى الصفحة».", "Under the Page content list.")),
            (A("اختر القسم", "Choose the section"), A("ابحث بالاسم أو تصفّح القائمة، ثم اضغط «إضافة». يظهر القسم في آخر الصفحة.", "Search by name or scroll the list, then click Add. The section is added at the end of the page.")),
        ]) + shot(f"{img}/ui-add-section.jpg", A("نافذة إضافة قسم جديد.", "The Add new section window."), "add section", lang)
        + h2(A("الترتيب", "Reorder"), "order")
        + "<p>" + A("اسحب القسم من أيقونة النقاط ⋮⋮ وأفلته في مكانه.", "Drag a section by its ⋮⋮ handle and drop it in place.") + "</p>"
        + h2(A("إخفاء، إعادة تسمية، تكرار، حذف", "Hide, rename, duplicate, delete"), "menu")
        + "<p>" + A("قائمة ⋮ بجانب كل قسم فيها: إخفاء (يبقى القسم بإعداداته ولا يظهر للزوار)، إعادة تسمية (الاسم في المحرر فقط)، تكرار، نسخ القسم إلى اللغة الإنجليزية، وحذف.",
                    "The ⋮ menu next to each section has: Hide (keeps the section and its settings but visitors don't see it), Rename (editor name only), Duplicate, Copy section to English language, and Delete.") + "</p>"
        + shot(f"{img}/ui-section-more.jpg", A("قائمة خيارات القسم.", "The section options menu."), "section menu", lang)
        + note(A("الإخفاء أفضل من الحذف للأقسام الموسمية مثل العد التنازلي: تعيد إظهارها في العرض القادم بنفس إعداداتها.",
                 "Hiding beats deleting for seasonal sections like Countdown Timer: show them again next offer with the same settings."))
        + h2(A("اللغتان", "Two languages"), "langs")
        + "<p>" + A("لكل لغة نسخة مستقلة من الأقسام ومحتواها. بعد تجهيز العربية استخدم «نسخ القسم إلى اللغة الإنجليزية» ثم ترجم النصوص من محدد اللغة أعلى المحرر.",
                    "Each language has its own copy of the sections and their content. Once Arabic is ready, use Copy section to English language, then translate the text after switching the language at the top of the editor.") + "</p>")
    P.append(Page("sections-manage", A("إدارة الأقسام", "Managing sections"),
        A("أضف الأقسام ورتّبها وأخفها، وانسخها بين العربية والإنجليزية.", "Add, reorder and hide sections, and copy them between Arabic and English."),
        manage, group="start", file="03-manage-sections.md",
        toc=[("add", A("إضافة قسم", "Add a section")), ("order", A("الترتيب", "Reorder")), ("menu", A("خيارات القسم", "Section menu")), ("langs", A("اللغتان", "Two languages"))]))

    # ---------- presets
    cards = "".join(
        f'<div class="pc"><img loading="lazy" src="{pic}/{f}" alt=""><div><b>{e(L(n, lang))}</b><small class="ltr">{k}</small><p>{e(L(d, lang))}</p></div></div>'
        for k, n, f, d in C.PRESETS)
    P.append(Page("presets", A("المتاجر الجاهزة", "Presets"),
        A("خمسة متاجر جاهزة داخل نبض. كل منها صفحة رئيسية كاملة بترتيب أقسام وألوان تناسب نوعًا من المتاجر. اختر الأقرب لك ثم عدّل.",
          "Five ready-made stores inside Nabd. Each is a full home page with sections and colours for one kind of store. Pick the closest, then adjust."),
        h2(A("الخمسة", "The five"), "list") + f'<div class="pgrid">{cards}</div>'
        + h2(A("تطبيق متجر جاهز", "Apply a preset"), "apply")
        + steps([OPEN_EDITOR[lang],
                 (A("اضغط «معاينة القوالب»", "Click Preview presets"), A("الرابط أعلى قائمة الأقسام.", "The link above the sections list.")),
                 (A("قارن", "Compare"), A("تنقّل بين التبويبات لترى كل متجر على الكمبيوتر والجوال.", "Switch between the tabs to see each store on desktop and mobile.")),
                 (A("طبّق", "Apply"), A("اضغط «تطبيق». ستُستبدل بنية الصفحة بالمتجر الجديد، ويُنقل محتواك تلقائيًا حيث أمكن.", "Click Apply. The page structure is replaced with the new store; your content is carried over where possible.")),
                 PUBLISH[lang]])
        + shot(f"{img}/ui-presets.jpg", A("نافذة المتاجر الجاهزة.", "The presets window."), "presets", lang)
        + note(A("قبل التطبيق احفظ نسخة من إعداداتك: المزيد ⋮ ← تصدير. ويمكنك أيضًا الرجوع من «سجل التعديلات» بعد النشر.",
                 "Before applying, save a copy of your settings: More ⋮ → Export. You can also go back from History after publishing."), "warn:"),
        group="start", file="04-presets.md",
        toc=[("list", A("الخمسة", "The five")), ("apply", A("تطبيق متجر جاهز", "Apply a preset"))]))

    # ---------- global settings
    def gpage(slug, gids, title, file, shots_):
        body = ""
        toc = []
        for gid in gids:
            g = th.group(gid)
            gname = L(g["name"], lang)
            body += h2(gname, gid) + "<p>" + e(L(C.GLOBAL[gid], lang)) + "</p>"
            toc.append((gid, gname))
            if gid in shots_:
                body += shot(f"{img}/{shots_[gid]}", f"{A('إعدادات القالب', 'Theme settings')} ← {gname}" if lang == "ar" else f"Theme settings → {gname}", "settings", lang)
            body += table(g["settings"], lang)
        lead = A("افتح المحرر واضغط أيقونة الترس أعلى لوحة الأقسام لتصل إلى هذه الإعدادات. تنطبق على المتجر كله.",
                 "Open the editor and click the gear icon above the sections panel to reach these settings. They apply to the whole store.")
        body = steps([OPEN_EDITOR[lang], (A("افتح الإعدادات", "Open settings"), A("أيقونة الترس بجانب «أقسام الصفحة الرئيسية».", "The gear icon next to Home page sections.") + crumbs([A("الإعدادات", "Settings"), title], lang)), PUBLISH[lang]]) + body
        return Page(slug, title, lead, body, group="design", file=file, toc=toc)

    P.append(gpage("look", ["product_card", "font", "theme"], A("الألوان والخط والبطاقات", "Colours, font & cards"), "05-look.md",
                   {"product_card": "settings-index.jpg", "theme": "settings-colors.jpg"}))
    P[-1].body += shot(f"{img}/settings-shape.jpg", A("انحناء الزوايا وشكل الأزرار.", "Corner radius and button shape."), "settings", lang)
    P.append(gpage("gifting", ["gifting"], A("الإهداء", "Gifting"), "06-gifting.md", {"gifting": "settings-gifting.jpg"}))
    P.append(gpage("components", ["components"], A("واتساب والنوافذ والإعلانات", "WhatsApp, popup & ads"), "07-components.md", {"components": "settings-components.jpg"}))
    P[-1].body = P[-1].body.replace("</table></div>", "</table></div>" + note(A("اكتب رقم واتساب بالصيغة الدولية بدون + أو صفر في البداية، مثل 9665XXXXXXXX.", "Enter the WhatsApp number in international format without + or a leading zero, such as 9665XXXXXXXX.")), 1)
    P.append(gpage("seo", ["seo"], A("محركات البحث والمشاركة", "SEO & sharing"), "08-seo.md", {"seo": "settings-seo.jpg"}))

    # ---------- seasons
    sg = th.group("seasonal")
    mode = next(s for s in sg["settings"] if s["id"] == "mode")
    cards = "".join(
        f'<div class="sz"><img loading="lazy" src="{pic}/season-{o["value"]}.jpg" alt=""><div><b>{e(L(o["label"], lang))}</b><small class="ltr">{o["value"]}</small></div></div>'
        for o in mode["options"] if o["value"] != "default")
    P.append(Page("seasons", A("المواسم السعودية", "Saudi seasons"),
        A("غيّر واجهة متجرك لرمضان أو اليوم الوطني أو أي من 13 موسمًا بخيار واحد: صورة الواجهة ورسالة الترحيب والمؤثرات وعدّاد العروض تتبدّل معًا.",
          "Dress your store for Ramadan, National Day or any of 13 seasons with one setting: the hero image, greeting, effects and sale countdown change together."),
        shot(f"{pic}/season-ramadan.jpg", A("متجر نبض في وضع رمضان.", "A Nabd store in Ramadan mode."), "preview — ramadan", lang)
        + h2(A("الخطوات", "Steps"), "steps")
        + steps([OPEN_EDITOR[lang],
                 (A("افتح المواسم", "Open Seasonal Modes"), crumbs([A("الإعدادات", "Settings"), L(sg["name"], lang)], lang)),
                 (A("فعّل واختر الموسم", "Turn on and choose"), A("فعّل «تفعيل الأوضاع الموسمية» ثم اختر من «الوضع الموسمي».", "Turn on Enable Seasonal Modes, then choose from Seasonal Mode.")),
                 (A("خصّص ما يظهر", "Choose what shows"), A("رسالة الترحيب، المؤثرات المتحركة، صورة الموسم، وعدّاد العرض. كلها اختيارية.", "Greeting, animated effects, the season's image and the sale countdown. All optional.")),
                 PUBLISH[lang]])
        + note(A("بعد انتهاء الموسم ارجع إلى «افتراضي (طوال العام)». صورة كل موسم مدمجة، ويمكنك استبدالها بصورتك: 2000 × 1120 للكمبيوتر و828 × 1400 للجوال.",
                 "When the season ends, switch back to Default (year-round). Each season has a built-in image you can replace: 2000 × 1120 desktop and 828 × 1400 mobile."))
        + shot(f"{img}/settings-seasonal.jpg", A("إعدادات المواسم.", "Seasonal settings."), "settings", lang)
        + h2(A("المواسم الثلاثة عشر", "The 13 seasons"), "list") + f'<div class="grid13">{cards}</div>'
        + h2(A("كل الإعدادات", "All settings"), "settings") + table(sg["settings"], lang),
        group="design", file="09-seasons.md",
        toc=[("steps", A("الخطوات", "Steps")), ("list", A("المواسم", "The seasons")), ("settings", A("كل الإعدادات", "All settings"))]))

    # ---------- header / footer
    def hf(slug, schema, intro, prefix, shotmap, title, file):
        body, toc = "", []
        for g in schema["groups"]:
            gname = L(g["name"], lang)
            body += h2(gname, g["id"])
            toc.append((g["id"], gname))
            if g["id"] in shotmap:
                body += shot(f"{img}/{prefix}-{shotmap[g['id']]}.jpg", gname, "editor", lang)
            body += table(g["settings"], lang)
        pre = steps([OPEN_EDITOR[lang],
                     (A("اختر الجزء", "Pick the part"), A(f"في مجموعة «{L(schema['name'], 'ar')}» اضغط القلم بجانب الجزء الذي تريد تعديله.", f"In the {L(schema['name'], 'en')} group, click the pencil next to the part you want to edit.")),
                     PUBLISH[lang]])
        return Page(slug, title, e(L(intro, lang)), pre + body, group="layout", file=file, toc=toc)

    hids = [g["id"] for g in th.header["groups"]]
    fids = [g["id"] for g in th.footer["groups"]]
    hmap = dict(zip(hids, ["settings", "category-menu", "search", "logo", "announcement"]))
    fmap = dict(zip(fids, ["logo", "link-groups", "about", "contact"]))
    P.append(hf("header", th.header, C.HEADER, "hdr", hmap, A("أعلى الصفحة", "Header"), "10-header.md"))
    P.append(hf("footer", th.footer, C.FOOTER, "ftr", fmap, A("أسفل الصفحة", "Footer"), "11-footer.md"))

    # ---------- sections
    idx = ""
    for gkey, gname, ids in C.SECTION_GROUPS:
        idx += h2(L(gname, lang), gkey) + '<div class="slist">'
        for sid in ids:
            s = th.sections[sid]
            idx += f'<a href="s-{sid}.html"><b>{e(L(s["name"], lang))}</b><span>{e(L(C.SECTIONS[sid], lang))}</span>{"<i>" + t("on_home", lang) + "</i>" if sid in th.home else ""}</a>'
        idx += "</div>"
    P.append(Page("sections", A("أقسام الصفحة", "Page sections"),
        A(f"نبض فيه {len(th.sections)} قسمًا تبني بها صفحتك. لكل قسم صفحة بخطوات إعداده وكل حقوله.",
          f"Nabd has {len(th.sections)} sections to build your page with. Each one has a page with setup steps and every field."),
        idx, group="sections", file="12-sections/README.md",
        toc=[(g, L(n, lang)) for g, n, _ in C.SECTION_GROUPS]))

    editorial = EDITORIAL
    for gkey, gname, ids in C.SECTION_GROUPS:
        for sid in ids:
            s = th.sections[sid]
            name = L(s["name"], lang)
            on_home = sid in th.home
            body = ""
            ed = ROOT / "assets" / "editor" / lang / f"sec-{sid}.jpg"
            pv = ROOT / "assets" / "editor" / lang / f"pv-{sid}.jpg"
            if sid in editorial and pv.exists():
                body += shot(f"{img}/pv-{sid}.jpg", t("preview_shot", lang), name, lang)
            elif ed.exists():
                body += shot(f"{img}/sec-{sid}.jpg", f'{t("editor_shot", lang)}: {name}', name, lang)
            where = (A(f"تحت «محتوى الصفحة» اضغط القلم بجانب «{name}».", f"Under Page content, click the pencil next to {name}.") if on_home else
                     A(f"اضغط «إضافة قسم» أسفل محتوى الصفحة، ابحث عن «{name}» ثم اضغط «إضافة».", f"Click Add section under Page content, search for {name}, then click Add."))
            body += h2(t("steps", lang), "steps") + steps([
                OPEN_EDITOR[lang],
                (A("افتح القسم", "Open the section"), where),
                (A("عدّل الحقول", "Fill in the fields"), A("كل حقل موضّح في الجدول أدناه. التغيير يظهر فورًا في المعاينة.", "Every field is described in the table below. Changes show right away in the preview.")),
                (A("رتّب القسم", "Place it"), A('اسحبه من ⋮⋮ إلى مكانه في الصفحة. <a href="sections-manage.html">المزيد عن إدارة الأقسام</a>.', 'Drag it by ⋮⋮ to its place on the page. <a href="sections-manage.html">More on managing sections</a>.')),
                PUBLISH[lang]])
            if sid in C.TIPS:
                body += note(e(L(C.TIPS[sid], lang)))
            body += h2(t("settings", lang), "settings") + table(s.get("settings", []), lang)
            if sid == "nabd-home-block" and (ROOT / "assets" / "editor" / lang / "sec-subscription-plans.jpg").exists():
                body = shot(f"{img}/sec-subscription-plans.jpg", f'{t("editor_shot", lang)}: {name}', name, lang) + body
            P.append(Page(f"s-{sid}", name, e(L(C.SECTIONS[sid], lang)) + f' <span class="badge">{t("on_home", lang) if on_home else t("not_home", lang)}</span>',
                          body, group=f"sec:{gkey}", file=f"12-sections/{sid}.md",
                          toc=[("steps", t("steps", lang)), ("settings", t("settings", lang))]))

    # ---------- help
    sizes = []
    def scan(where, settings):
        for s in settings:
            if s.get("type") == "image" and s.get("info") and re.search(r"\d+\s*[×x]\s*\d+", L(s["info"], "en")):
                sizes.append((where, L(s["label"], lang), L(s["info"], lang)))
            if s.get("type") == "list":
                scan(where, s.get("settings", []))
    for gkey, gname, ids in C.SECTION_GROUPS:
        for sid in ids:
            scan(f'<a href="s-{sid}.html">{e(L(th.sections[sid]["name"], lang))}</a>', th.sections[sid].get("settings", []))
    for g in th.header["groups"]:
        scan(f'<a href="header.html">{e(L(g["name"], lang))}</a>', g["settings"])
    for g in th.layout["groups"]:
        scan(f'<a href="{"seasons" if g["id"] == "seasonal" else "components" if g["id"] == "components" else "seo" if g["id"] == "seo" else "look"}.html">{e(L(g["name"], lang))}</a>', g["settings"])
    seen, srows = set(), []
    for w, lab, info in sizes:
        k = (w, lab)
        if k in seen:
            continue
        seen.add(k)
        srows.append(f"<tr><td>{w}</td><td>{e(lab)}</td><td>{e(info)}</td></tr>")
    P.append(Page("image-sizes", A("مقاسات الصور", "Image sizes"),
        A("كل مكان صورة في القالب ومقاسه الموصى به. استخدم JPG أو WebP وابقِ الحجم تحت 500 كيلوبايت للصور الكبيرة.",
          "Every image slot in the theme with its recommended size. Use JPG or WebP and keep large images under 500 KB."),
        f'<div class="tw"><table class="st sizes"><thead><tr><th>{A("القسم", "Section")}</th><th>{A("الحقل", "Field")}</th><th>{A("المقاس", "Size")}</th></tr></thead><tbody>{"".join(srows)}</tbody></table></div>',
        group="help", file="13-image-sizes.md"))

    faq = "".join(f'<details class="fq"><summary>{e(q_ar if lang == "ar" else q_en)}</summary><p>{e(a_ar if lang == "ar" else a_en)}</p></details>'
                  for q_ar, q_en, a_ar, a_en in C.FAQ)
    P.append(Page("faq", A("الأسئلة الشائعة", "FAQ"), A("أكثر ما يسأل عنه التجار.", "What merchants ask most."), faq, group="help", file="14-faq.md"))

    wa = C.SUPPORT["whatsapp"]
    num = f"+{wa}" if wa else A("يُضاف قريبًا", "coming soon")
    P.append(Page("support", A("الدعم", "Support"),
        A("أرسل رابط متجرك وصورة من الشاشة، ونرد خلال ساعات العمل. الدعم يشمل القالب وإعداداته، أما الدفع والشحن والتطبيقات فمن دعم زد.",
          "Send your store link and a screenshot; we reply during working hours. Support covers the theme and its settings. Payments, shipping and apps go to Zid support."),
        f'<pre class="term ltr"><span class="grn">$</span> whatsapp --support\nnumber   <a href="{wa_href('../')}">{e(num)}</a>\nemail    <a href="mailto:{C.SUPPORT['email']}">{C.SUPPORT['email']}</a>\nhours    {e(L(C.SUPPORT["hours"], "en"))}\nreply    {e(L(C.SUPPORT["reply"], "en"))}\nlangs    ar, en</pre>'
        + "<p>" + A("قبل أن تراسلنا جرّب: حدّث الصفحة بعد النشر، وتأكد أنك تعدّل اللغة الصحيحة.", "Before you write: refresh after publishing, and check you're editing the right language.") + "</p>",
        group="help", file="support.md"))

    P.append(Page("changelog", A("سجل التحديثات والتراخيص", "Changelog & licences"), "",
        h2(A("الإصدارات", "Releases"), "rel") + f'<pre class="term ltr">v1.0.0  2026-12  {A("الإصدار الأول", "first release")}</pre>'
        + h2(A("التراخيص", "Licences"), "lic")
        + "<p>" + A("نبض من تصميم وتطوير Eunas.J. بُني القالب على قالب Growth الرسمي من زد (رخصة MIT، حقوق Zid) وتُرفق رخصته مع القالب. الخط IBM Plex Sans Arabic برخصة SIL Open Font License.",
                    "Nabd is designed and built by Eunas.J. It is based on Zid's official Growth theme (MIT licence, copyright Zid), whose licence ships with the theme. The IBM Plex Sans Arabic font is under the SIL Open Font License.") + "</p>",
        group="help", file="changelog.md"))
    return P

NAV = [
    ("start", ("البداية", "Get started"), ["install", "editor", "sections-manage", "presets"]),
    ("design", ("التصميم", "Design"), ["look", "seasons", "gifting", "components", "seo"]),
    ("layout", ("أعلى وأسفل الصفحة", "Header & footer"), ["header", "footer"]),
]

# ------------------------------------------------------------------ render
def sidebar(pages, cur, lang):
    by = {p.slug: p for p in pages}
    out = ['<div class="root ltr">~/guides/nabd</div>']
    def det(title, slugs, open_):
        links = "".join(f'<a href="{s}.html"{" class=on" if s == cur.slug else ""}>{e(by[s].title)}</a>' for s in slugs)
        return f'<details{" open" if open_ else ""}><summary>{e(title)}</summary>{links}</details>'
    for key, name, slugs in NAV:
        out.append(det(L(name, lang), slugs, cur.slug in slugs or cur.slug == "index"))
    out.append(det(L(("أقسام الصفحة", "Page sections"), lang), ["sections"], cur.slug == "sections"))
    for gkey, gname, ids in C.SECTION_GROUPS:
        slugs = [f"s-{i}" for i in ids]
        out.append(det("· " + L(gname, lang), slugs, cur.slug in slugs))
    out.append(det(L(("مساعدة", "Help"), lang), ["image-sizes", "faq", "support", "changelog"], cur.group == "help" or cur.slug == "index"))
    return "".join(out)

WA_SVG = '<svg width="0" height="0" style="position:absolute"><symbol id="wa" viewBox="0 0 24 24"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></symbol></svg>'

def wa_href(depth):
    n = C.SUPPORT["whatsapp"]
    from urllib.parse import quote
    return f"https://wa.me/{n}?text={quote(C.SUPPORT['message'])}" if n else f"{depth}nabd/support.html"

SITE = "https://eunasj.github.io/guides/"

def og_tags(lang, title, desc, theme="nabd"):
    img = f"{SITE}assets/img/og-{theme}-{lang}.jpg"
    return (f'<meta property="og:type" content="website">\n'
            f'<meta property="og:site_name" content="Eunas.J guides">\n'
            f'<meta property="og:locale" content="{"ar_SA" if lang == "ar" else "en_US"}">\n'
            f'<meta property="og:title" content="{e(title)}">\n'
            f'<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:image" content="{img}">\n'
            f'<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:image" content="{img}">')

def shell(lang, title, body, depth, alt_href, desc="", theme="nabd"):
    d = "rtl" if lang == "ar" else "ltr"
    other = OTHER[lang]
    lang_sw = (f'<div class="lang"><a href="{alt_href if lang == "en" else "#"}" class="{"on" if lang == "ar" else ""}" hreflang="ar">ع</a>'
               f'<a href="{alt_href if lang == "ar" else "#"}" class="{"on" if lang == "en" else ""}" hreflang="en">EN</a></div>')
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{og_tags(lang, title, desc, theme)}
<link rel="alternate" hreflang="{other}" href="{alt_href}">
<link rel="stylesheet" href="{depth}../assets/site.css">
<script>window.GUIDE={{lang:"{lang}",base:"{depth}"}}</script>
<script defer src="{depth}../assets/site.js"></script>
</head>
<body>
{WA_SVG}
<header class="top"><div class="in">
  <a class="logo ltr" href="{depth}index.html"><b>eunas.j</b><span>/guides</span></a>
  <a class="home-link" href="{PORTFOLIO}">{t("home_link", lang)}</a>
  <div class="k"><span class="pr ltr">$ grep</span><input id="q" type="search" autocomplete="off" placeholder="{t("search", lang)}" aria-label="{t("search", lang)}"><kbd>/</kbd><div id="res" class="res" hidden></div></div>
  {lang_sw}
  <a class="wa" href="{wa_href(depth)}"><svg><use href="#wa"/></svg><span class="t">{t("support", lang)}</span></a>
</div></header>
{body}
<footer><div class="in">
  <span class="ltr">© Eunas.J · <a href="{PORTFOLIO}">eunasj.github.io</a></span>
  <span><a href="{depth}{theme}/changelog.html">{t("changelog", lang)}</a> · <a href="{depth}{theme}/changelog.html#lic">{t("licences", lang)}</a></span>
</div></footer>
<a class="fab" href="{wa_href(depth)}" aria-label="WhatsApp"><svg><use href="#wa"/></svg></a>
</body>
</html>
"""

def render_page(p, pages, lang, i):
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
  <div class="path ltr"><a href="../index.html">~/guides</a> / <a href="index.html">nabd</a> / <span class="amb">{e(p.file)}</span></div>
  <h1>{e(p.title)}</h1>
  <div class="meta ltr">nabd v{C.THEME["version"]} · updated 2026-12</div>
  {lead}
  {p.body}
  {pager}
  <div class="help"><span>{t("didnt", lang)}</span><a class="wa" href="{wa_href('../')}"><svg><use href="#wa"/></svg>{t("ask", lang)}</a></div>
</article>
<aside class="toc">{('<div class="t ltr">' + t("toc", lang) + "</div>" + toc) if toc else ""}<div class="ver ltr">nabd v{C.THEME["version"]}<br>theme for zid</div></aside>
</main>"""
    return shell(lang, f"{p.title} · {L(C.THEME['name'], lang)} · Eunas.J", body, "../", f"../../{OTHER[lang]}/nabd/{p.slug}.html", re.sub("<[^>]+>", "", p.lead)[:160])

def render_theme_index(pages, lang):
    A = lambda ar, en: ar if lang == "ar" else en  # noqa: E731
    by = {p.slug: p for p in pages}
    q = [("01-install", "install"), ("02-editor", "editor"), ("04-presets", "presets"), ("09-seasons", "seasons"),
         ("05-look", "look"), ("10-header", "header"), ("12-sections", "sections"), ("13-image-sizes", "image-sizes")]
    cards = "".join(f'<a class="q" href="{s}.html"><code class="ltr">{c}</code><b>{e(by[s].title)}</b><span>{re.sub("<[^>]+>", "", by[s].lead)[:120]}</span><i>cat →</i></a>' for c, s in q)
    body = f"""<main class="wrap">
<section class="hero">
  <div>
    <div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~/guides$</span> cd nabd &amp;&amp; cat README</div>
    <h1>{A("دليل قالب <em>نبض</em>", "The <em>Nabd</em> theme guide")}</h1>
    <p>{e(L(C.THEME["tag"], lang))} {A("هنا كل إعداد في محرر زد، خطوة بخطوة وبالصور.", "Every setting in the Zid editor is here, step by step with screenshots.")}</p>
    <div class="btns"><a class="btn solid" href="install.html">{A("ابدأ من التثبيت", "Start with install")} →</a><a class="btn" href="{C.THEME["demo"]}">{A("المتجر التجريبي", "Live demo")}</a></div>
  </div>
  <img class="heroimg" src="../../assets/img/hero.jpg" alt="">
</section>
<div class="sh"><div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~/guides/nabd$</span> quickstart</div></div>
<div class="qs">{cards}</div>
</main>"""
    return shell(lang, f"{L(C.THEME['name'], lang)} · {A('دليل القالب', 'Theme guide')} · Eunas.J", body, "../", f"../../{OTHER[lang]}/nabd/index.html", L(C.THEME["tag"], lang))

def render_hub(lang):
    A = lambda ar, en: ar if lang == "ar" else en  # noqa: E731
    body = f"""<main class="wrap">
<section class="hero">
  <div>
    <div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~$</span> cd ~/guides &amp;&amp; cat README</div>
    <h1>{A("أدلة قوالب <em>Eunas.J</em> لمتاجر زد", "Guides for <em>Eunas.J</em> themes on Zid")}</h1>
    <p>{A("كل ما تحتاجه لتشغيل متجرك بقوالبنا: التثبيت، المتاجر الجاهزة، الأقسام، المواسم والتخصيص. بالعربية والإنجليزية، ومعك الدعم على واتساب.", "Everything you need to run your store on our themes: install, presets, sections, seasons and customisation. In Arabic and English, with support on WhatsApp.")}</p>
    <div class="btns"><a class="btn solid" href="nabd/index.html">{A("دليل نبض", "Nabd guide")} →</a><a class="btn" href="nabd-landing/index.html">{A("دليل صفحة الهبوط", "Landing page guide")}</a></div>
  </div>
  <div class="tree ltr"><span class="dim">~/guides</span>
├── <a class="d" href="nabd/index.html">nabd/</a>               <span class="grn">v{C.THEME["version"]}</span>
│   ├── <a href="nabd/install.html">01-install.md</a>
│   ├── <a href="nabd/editor.html">02-editor.md</a>
│   ├── <a href="nabd/presets.html">04-presets.md</a>
│   ├── <a href="nabd/look.html">05-look.md</a>
│   ├── <a href="nabd/seasons.html" class="amb">09-seasons.md</a>
│   ├── <a href="nabd/sections.html">12-sections/</a>       <span class="dim">41 files</span>
│   └── <a href="nabd/faq.html">14-faq.md</a>
├── <a class="d" href="nabd-landing/index.html">nabd-landing/</a>       <span class="grn">v1.0</span>
│   ├── <a href="nabd-landing/install.html">01-install.md</a>
│   ├── <a href="nabd-landing/presets.html">03-presets.md</a>
│   ├── <a href="nabd-landing/guide-first-page.html" class="amb">guides/</a>            <span class="dim">6 files</span>
│   └── <a href="nabd-landing/sections.html">07-sections/</a>       <span class="dim">16 files</span>
└── <span class="dim">next-theme/          {A("قريبًا", "soon")}</span></div>
</section>
<div class="sh"><div class="cmd ltr"><span class="p"><b>merchant@zid</b>:~/guides$</span> ls --themes</div></div>
<div class="themes">
  <a class="th" href="nabd/index.html"><img src="../assets/img/hero.jpg" alt=""><div class="b"><h3><span>{e(L(C.THEME["name"], lang))}</span><span class="tagv ltr">v{C.THEME["version"]}</span></h3><p>{e(L(C.THEME["tag"], lang))}</p></div></a>
  <a class="th" href="nabd-landing/index.html"><img src="../assets/landing/preset-single-{lang}.jpg" alt=""><div class="b"><h3><span>{A("نبض · صفحة هبوط", "Nabd Landing")}</span><span class="tagv ltr">v1.0</span></h3><p>{A("صفحة هبوط لمنتج واحد بتصميم نبض: واجهة كبيرة، بطاقات مصوّرة للأحجام، و19 قالبًا جاهزًا منها 13 موسمًا.", "A single-product landing page in the Nabd design: big hero, picture cards for sizes, and 19 presets including 13 seasons.")}</p></div></a>
  <div class="th soon"><span><span class="ltr">mkdir next-theme/</span><br>{A("القالب القادم، قريبًا", "The next theme, coming soon")}</span></div>
</div>
</main>"""
    return shell(lang, A("أدلة قوالب Eunas.J", "Eunas.J theme guides"), body, "", f"../{OTHER[lang]}/index.html",
                 A("أدلة استخدام قوالب Eunas.J لمتاجر زد", "User guides for Eunas.J themes on Zid"))

EDITORIAL = {"subscription-plans", "loyalty-band", "gift-guide", "behind-the-roast", "coffee-origins", "size-comparison",
             "grind-guide", "morning-ritual", "photo-reviews", "journal-strip", "cafe-pickup", "faq-teaser"}

# ------------------------------------------------------------------ assets
def crop_previews():
    """For editorial sections the live store still shows the older editorial
    block, so we use the preview pane of the screenshot instead of the panel."""
    boxes = {"en": (316, 62, 1250, 736), "ar": (12, 62, 1250, 712)}  # x, y, w, h
    for lang, (x, y, w, h) in boxes.items():
        d = ROOT / "assets" / "editor" / lang
        for f in d.glob("sec-*.jpg"):
            if f.name[4:-4] not in EDITORIAL:
                continue
            out = d / f"pv-{f.name[4:]}"
            if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
                continue
            subprocess.run(["sips", "-c", str(h), str(w), "--cropOffset", str(y), str(x), str(f), "--out", str(out)],
                           check=True, capture_output=True)

def copy_assets():
    a = OUT / "assets"
    if a.exists():
        shutil.rmtree(a)
    (a / "fonts").mkdir(parents=True)
    shutil.copytree(ROOT / "assets" / "editor", a / "editor")
    shutil.copytree(ROOT / "assets" / "img", a / "img")
    for f in (ROOT / "assets" / "fonts").glob("*.woff2"):
        shutil.copy(f, a / "fonts")
    css = (ROOT / "src" / "site.css").read_text() + (ROOT / "src" / "extra.css").read_text()
    (a / "site.css").write_text(css.replace('url("../../assets/fonts/', 'url("fonts/'))
    shutil.copy(ROOT / "src" / "site.js", a / "site.js")

def search_index(pages, lang):
    items = []
    for p in pages:
        text = re.sub(r"<[^>]+>", " ", p.lead + " " + p.body)
        text = re.sub(r"\s+", " ", html.unescape(text)).strip()
        items.append({"t": p.title, "u": f"nabd/{p.slug}.html", "x": text[:4000]})
    return items

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", default=str(Path.home() / "Projects/zid/themes/nabd-theme"))
    ap.add_argument("--landing", default=str(Path.home() / "Projects/zid/themes/nabd-landing"))
    args = ap.parse_args()
    th = Theme(Path(args.theme))
    missing = [g for _, _, ids in C.SECTION_GROUPS for g in ids if g not in th.sections]
    extra = [s for s in th.sections if s not in {i for _, _, ids in C.SECTION_GROUPS for i in ids}]
    if missing or extra:
        sys.exit(f"section mismatch: missing={missing} undocumented={extra}")
    crop_previews()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    copy_assets()
    count = 0
    for lang in LANGS:
        pages = build_pages(th, lang)
        d = OUT / lang / "nabd"
        d.mkdir(parents=True)
        for i, p in enumerate(pages):
            (d / f"{p.slug}.html").write_text(render_page(p, pages, lang, i))
            count += 1
        (d / "index.html").write_text(render_theme_index(pages, lang))
        (OUT / lang / "index.html").write_text(render_hub(lang))
        (OUT / lang / "search.json").write_text(json.dumps(search_index(pages, lang), ensure_ascii=False))
    (OUT / "index.html").write_text("""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Eunas.J guides</title>
<script>var l=(navigator.language||'ar').slice(0,2)==='en'?'en':'ar';try{l=localStorage.getItem('guide-lang')||l}catch(e){}location.replace(l+'/index.html')</script>
<meta http-equiv="refresh" content="0; url=ar/index.html"></head><body><a href="ar/index.html">العربية</a> · <a href="en/index.html">English</a></body></html>""")
    import landing
    count += landing.build(OUT, Path(args.landing))
    (OUT / ".nojekyll").write_text("")
    print(f"built {count} pages in {OUT}")

if __name__ == "__main__":
    main()
