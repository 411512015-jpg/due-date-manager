"""產生期末展示簡報（16:9，含講者備忘稿）。"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "docs" / "期末展示.pptx"

INK = RGBColor(0x14, 0x21, 0x1B)
CREAM = RGBColor(0xF6, 0xF3, 0xEA)
PAPER = RGBColor(0xFF, 0xFD, 0xF9)
GREEN = RGBColor(0x0A, 0xA9, 0x5A)
GREEN_DARK = RGBColor(0x08, 0x7A, 0x42)
LIME = RGBColor(0xC7, 0xF9, 0xD8)
ORANGE = RGBColor(0xF2, 0x80, 0x1F)
RED = RGBColor(0xE5, 0x48, 0x4D)
YELLOW = RGBColor(0xD9, 0xA8, 0x00)
MUTED = RGBColor(0x6B, 0x7A, 0x72)
DARK = RGBColor(0x14, 0x25, 0x1C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xB8, 0xD3, 0xC3)
LINE = RGBColor(0xE3, 0xE8, 0xE3)
FONT = "Microsoft JhengHei"

SITE_URL = "https://411512015-jpg.github.io/due-date-manager/"
REPO_URL = "https://github.com/411512015-jpg/due-date-manager"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def slide(bg=CREAM):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = bg
    return s


def rect(s, x, y, w, h, fill, line=None, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    return shp


def text(s, value, x, y, w, h, size=18, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0, font=FONT):
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = value.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = font
    return box


def footer(s, page, total, dark=False):
    color = RGBColor(0x6F, 0x8A, 0x7B) if dark else MUTED
    text(s, "到期日總管｜期末專題", 0.62, 7.02, 5, 0.3, size=9, color=color)
    text(s, f"{page} / {total}", 11.7, 7.02, 1, 0.3, size=9, color=color, align=PP_ALIGN.RIGHT)


def notes(s, value):
    s.notes_slide.notes_text_frame.text = value


TOTAL = 9

# ============ 1. 封面 ============
s = slide(DARK)
rect(s, 0, 0, 13.333, 7.5, DARK, shape=MSO_SHAPE.RECTANGLE)
text(s, "期末專題｜Web Application", 0.9, 1.15, 8, 0.4, size=13, color=GREEN, bold=True)
text(s, "⏰ 到期日總管", 0.9, 1.7, 11, 1.2, size=54, color=WHITE, bold=True)
text(s, "所有繳費與截止日，一個畫面看完", 0.9, 3.0, 10, 0.7, size=22, color=SOFT)
rect(s, 0.9, 3.95, 7.6, 0.75, RGBColor(0x1C, 0x35, 0x28))
text(s, "一句話「房租 每月5號 8500」→ 自動解析、紅黃綠燈排序",
     1.15, 4.06, 7.2, 0.55, size=14, color=LIME, bold=True)
text(s, "陳芊妤｜411512015", 0.9, 5.6, 6, 0.5, size=16, color=SOFT, bold=True)
text(s, SITE_URL, 0.9, 6.15, 9, 0.4, size=12, color=GREEN)
notes(s, "開場：大家有沒有忘過繳費期限？這個作品就是解決這件事。今天會直接上網操作給大家看。")

# ============ 2. 痛點 ============
s = slide()
text(s, "為什麼需要它", 0.62, 0.5, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "到期日散落在各處，忘一次就虧錢", 0.62, 0.9, 12, 0.8, size=30, bold=True)
cards = [
    ("📱", "LINE 群組", "「下週三前要交喔」\n看完就忘，沒人記住"),
    ("📧", "信件與公告", "繳費通知、選課提醒\n淹在信箱裡找不到"),
    ("💡", "全靠腦袋", "忘一次 = 罰金、逾期利息\n或錯過實習截止"),
]
for i, (emoji, title, body) in enumerate(cards):
    x = 0.62 + i * 4.15
    rect(s, x, 2.0, 3.85, 3.0, PAPER, line=LINE)
    text(s, emoji, x + 0.3, 2.25, 1, 0.7, size=32)
    text(s, title, x + 0.3, 3.0, 3.3, 0.5, size=18, bold=True)
    text(s, body, x + 0.3, 3.55, 3.3, 1.3, size=13, color=MUTED, spacing=1.3)
rect(s, 0.62, 5.5, 12.1, 1.0, DARK)
text(s, "痛點：不是沒有提醒工具，而是「輸入太麻煩」——懶得開 App、懶得打結構化表單",
     0.95, 5.72, 11.5, 0.6, size=15, color=LIME, bold=True)
footer(s, 2, TOTAL)
notes(s, "強調：市面上行事曆都要你「先選日期、再輸入標題」，三步驟，人就是懶。")

# ============ 3. 解決方案 ============
s = slide()
text(s, "解決方案", 0.62, 0.5, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "打一句話就好，其他交給解析器", 0.62, 0.9, 12, 0.8, size=30, bold=True)
rect(s, 0.62, 2.0, 12.1, 1.15, DARK)
text(s, "「房租 每月5號 8500」", 0.95, 2.28, 11.5, 0.6, size=24, color=WHITE, bold=True)
arrow_y = 3.5
text(s, "▼", 6.3, arrow_y, 1, 0.5, size=22, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
outs = [
    ("標題", "房租"),
    ("到期規則", "每月 5 號（自動重複）"),
    ("金額", "$8,500"),
    ("燈號", "綠色：還有 23 天"),
]
for i, (k, v) in enumerate(outs):
    x = 0.62 + i * 3.1
    rect(s, x, 4.2, 2.85, 1.5, PAPER, line=LINE)
    text(s, k, x + 0.25, 4.42, 2.4, 0.4, size=12, color=GREEN_DARK, bold=True)
    text(s, v, x + 0.25, 4.85, 2.4, 0.7, size=15, bold=True, spacing=1.15)
text(s, "支援寫法：12/20 ・ 3天後 ・ 明天/後天 ・ 每週五 ・ 每月5號 ・ 2026-12-25 ・ $8,500",
     0.62, 6.1, 12.1, 0.5, size=14, color=MUTED)
footer(s, 3, TOTAL)
notes(s, "核心差異：自然語言輸入，一個輸入框搞定，不用開表單。看不懂的輸入會紅色提示，不會默默加錯。")

# ============ 4. 畫面（大圖） ============
s = slide()
text(s, "實際畫面", 0.62, 0.42, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "紅黃綠燈，最急的自己浮上來", 0.62, 0.82, 12, 0.7, size=30, bold=True)
img = SHOTS / "site-full.png"
if img.exists():
    s.shapes.add_picture(str(img), Inches(0.62), Inches(1.7), height=Inches(5.1))
rect(s, 9.6, 1.7, 3.1, 5.1, PAPER, line=LINE)
text(s, "四個燈號", 9.85, 1.95, 2.6, 0.4, size=15, bold=True)
lights = [
    (RED, "紅：已逾期"),
    (ORANGE, "橙：3 天內"),
    (YELLOW, "黃：7 天內"),
    (GREEN, "綠：還早"),
]
for i, (c, label) in enumerate(lights):
    y = 2.5 + i * 0.62
    rect(s, 9.85, y + 0.05, 0.22, 0.22, c, shape=MSO_SHAPE.OVAL)
    text(s, label, 10.2, y, 2.4, 0.4, size=13, color=INK, bold=True)
text(s, "頂部即時統計", 9.85, 5.1, 2.6, 0.4, size=15, bold=True)
text(s, "• 已逾期／3 天內／7 天內\n• 本月要繳總金額\n• 逾期＋3 天內 →\n  🚨 這週要爆了 警告區",
     9.85, 5.5, 2.6, 1.3, size=12.5, color=MUTED, spacing=1.3)
footer(s, 4, TOTAL)
notes(s, "指著畫面講：紅色會閃爍；最上面的統計卡告诉你這個月要掏多少錢。")

# ============ 5. 技術：解析流程 ============
s = slide()
text(s, "技術（1/2）", 0.62, 0.5, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "一句話怎麼變成結構化資料", 0.62, 0.9, 12, 0.8, size=30, bold=True)
steps = [
    ("1. 切 token", "空白切分，\n依序掃描每個 token"),
    ("2. 規則匹配", "重複規則 → 相對日期\n→ 絕對日期 → 金額"),
    ("3. 標題回收", "用過的 token 刪除，\n剩下的就是標題"),
    ("4. 計算狀態", "下次到期日 → 天數\n→ 燈號分級"),
]
for i, (title, body) in enumerate(steps):
    x = 0.62 + i * 3.1
    rect(s, x, 2.1, 2.85, 2.3, PAPER, line=LINE)
    text(s, title, x + 0.25, 2.35, 2.4, 0.5, size=15, color=GREEN_DARK, bold=True)
    text(s, body, x + 0.25, 2.95, 2.4, 1.3, size=13, color=MUTED, spacing=1.3)
    if i < 3:
        text(s, "→", x + 2.87, 3.0, 0.3, 0.5, size=18, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
rect(s, 0.62, 4.85, 12.1, 1.7, DARK)
text(s, "重複到期日的計算", 0.95, 5.05, 5, 0.4, size=14, color=GREEN, bold=True)
text(s, "• 每月 N 號：今天已過 → 自動跳到下個月的 N 號\n"
        "• 每週 X：算出「下一個星期 X」是幾天後\n"
        "• 一次性的日期：直接算與今天的相差天數",
     0.95, 5.45, 11.5, 1.0, size=13.5, color=SOFT, spacing=1.35)
footer(s, 5, TOTAL)
notes(s, "強調不用 AI、不用雲端 API——純正規表示式與日期運算，所以零成本、離線也能用。")

# ============ 6. 技術：架構 ============
s = slide()
text(s, "技術（2/2）", 0.62, 0.5, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "純靜態網站：零後端、零費用、零個資風險", 0.62, 0.9, 12, 0.8, size=30, bold=True)
arch = [
    ("輸入", "index.html\n一個輸入框"),
    ("邏輯", "app.js\n解析＋燈號＋統計"),
    ("儲存", "localStorage\n資料不離開裝置"),
    ("部署", "GitHub Pages\npush 即上線"),
]
for i, (title, body) in enumerate(arch):
    x = 0.62 + i * 3.1
    fill = DARK if i == 3 else PAPER
    rect(s, x, 2.1, 2.85, 1.9, fill, line=None if i == 3 else LINE)
    tcol = LIME if i == 3 else GREEN_DARK
    bcol = SOFT if i == 3 else MUTED
    text(s, title, x + 0.25, 2.35, 2.4, 0.5, size=16, color=tcol, bold=True)
    text(s, body, x + 0.25, 2.9, 2.4, 1.0, size=13, color=bcol, spacing=1.3)
    if i < 3:
        text(s, "→", x + 2.87, 2.85, 0.3, 0.5, size=18, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
perks = [
    ("💰", "零成本", "GitHub Pages 免費"),
    ("🔒", "零個資", "資料只在你的瀏覽器"),
    ("⚡", "零延遲", "沒有伺服器等待"),
    ("📦", "可攜帶", "匯出 JSON 帶走"),
]
for i, (emoji, title, body) in enumerate(perks):
    x = 0.62 + i * 3.1
    rect(s, x, 4.5, 2.85, 1.7, PAPER, line=LINE)
    text(s, f"{emoji} {title}", x + 0.25, 4.75, 2.4, 0.5, size=15, bold=True)
    text(s, body, x + 0.25, 5.3, 2.4, 0.7, size=13, color=MUTED)
footer(s, 6, TOTAL)
notes(s, "因為沒有後端，所以不會有被駭、個資外洩的問題；也不用付任何雲端費用。")

# ============ 7. 現場操作 ============
s = slide(DARK)
rect(s, 0, 0, 13.333, 7.5, DARK, shape=MSO_SHAPE.RECTANGLE)
text(s, "LIVE DEMO", 0.9, 1.3, 6, 0.5, size=14, color=GREEN, bold=True)
text(s, "現在，實際操作給大家看", 0.9, 1.85, 11.5, 1.0, size=42, color=WHITE, bold=True)
demo_steps = [
    "STEP 1　現場打一句「房租 每月5號 8500」→ 看它被解析",
    "STEP 2　再打「卡費 12/20 3200」→ 觀察燈號與統計即時變化",
    "STEP 3　載入範例資料 → 「這週要爆了」警告區出現",
    "STEP 4　故意打錯 → 紅色錯誤提示，不會默默加錯",
]
for i, step in enumerate(demo_steps):
    text(s, step, 0.9, 3.2 + i * 0.72, 11.5, 0.6, size=17, color=SOFT)
rect(s, 0.9, 6.2, 11.5, 0.7, RGBColor(0x1C, 0x35, 0x28))
text(s, SITE_URL, 1.2, 6.34, 11, 0.5, size=15, color=LIME, bold=True)
notes(s, "實際操作：瀏覽器開正式網址，邊打邊講。手機也可以開給大家看（響應式）。")

# ============ 8. 測試與限制 ============
s = slide()
text(s, "測試與限制", 0.62, 0.5, 8, 0.5, size=13, color=GREEN_DARK, bold=True)
text(s, "驗證過什麼、還缺什麼", 0.62, 0.9, 12, 0.8, size=30, bold=True)
rect(s, 0.62, 2.0, 6.0, 4.4, PAPER, line=LINE)
text(s, "✅ 驗證項目", 0.9, 2.25, 5.4, 0.5, size=17, color=GREEN_DARK, bold=True)
text(s, "• 解析：每月/每週/相對/絕對日期、金額\n"
        "  共 11 組案例實測通過\n"
        "• 錯誤輸入：紅色提示、不新增資料\n"
        "• 統計：逾期/3天/7天/本月總額正確\n"
        "• 重新整理後資料仍在（localStorage）\n"
        "• 刪除、篩選、匯出匯入正常\n"
        "• 正式網址實機驗證（GitHub Pages）",
     0.9, 2.8, 5.4, 3.4, size=13.5, color=MUTED, spacing=1.42)
rect(s, 6.9, 2.0, 5.8, 4.4, PAPER, line=LINE)
text(s, "⚠️ 已知限制與下一步", 7.18, 2.25, 5.2, 0.5, size=17, color=ORANGE, bold=True)
text(s, "• 資料存在瀏覽器，換裝置要手動匯出\n"
        "  → 下一步：雲端同步（需登入）\n\n"
        "• 沒有推播通知，靠每天打開看\n"
        "  → 下一步：LINE/Email 到期提醒\n\n"
        "• 金額沒有記帳功能，只做提醒\n"
        "  → 下一步：串接記帳或試算表",
     7.18, 2.8, 5.2, 3.4, size=13.5, color=MUTED, spacing=1.42)
footer(s, 8, TOTAL)
notes(s, "誠實講限制是加分的：知道边界、也知道下一步往哪裡走。")

# ============ 9. 結尾 ============
s = slide(DARK)
rect(s, 0, 0, 13.333, 7.5, DARK, shape=MSO_SHAPE.RECTANGLE)
text(s, "⏰ 到期日總管", 0.9, 1.7, 11, 1.0, size=44, color=WHITE, bold=True)
text(s, "現在就打開，把這個月的到期日全部丟進去", 0.9, 3.0, 11, 0.6, size=20, color=SOFT)
rect(s, 0.9, 3.9, 11.5, 0.75, RGBColor(0x1C, 0x35, 0x28))
text(s, f"🌐 {SITE_URL}", 1.2, 4.04, 11, 0.5, size=15, color=LIME, bold=True)
rect(s, 0.9, 4.85, 11.5, 0.75, RGBColor(0x1C, 0x35, 0x28))
text(s, f"📦 {REPO_URL}", 1.2, 4.99, 11, 0.5, size=15, color=LIME, bold=True)
text(s, "陳芊妤｜411512015", 0.9, 6.1, 6, 0.5, size=16, color=SOFT, bold=True)
text(s, "謝謝聆聽，歡迎現場試用", 0.9, 6.55, 8, 0.5, size=14, color=GREEN)
notes(s, "收尾：報網址，邀請大家掃碼試用。Q&A。")

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(str(OUT))
print("saved:", OUT)
