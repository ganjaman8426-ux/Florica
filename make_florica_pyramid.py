"""Генерация пирамиды команды Florica (9 человек) в фирменной гамме."""
import os

from PIL import Image, ImageDraw, ImageFont

IVORY = (246, 241, 231)
SAGE = (138, 155, 124)
CHARCOAL = (51, 51, 46)
GOLD = (191, 167, 106)

W, H = 1700, 1720
img = Image.new("RGB", (W, H), IVORY)
d = ImageDraw.Draw(img)

FONT_DIR = "C:/Windows/Fonts"


def find_font(names):
    for n in names:
        p = os.path.join(FONT_DIR, n)
        if os.path.exists(p):
            return p
    return os.path.join(FONT_DIR, "arial.ttf")


SERIF = find_font(["georgia.ttf", "times.ttf", "segoeui.ttf"])
SANS = find_font(["arial.ttf", "segoeui.ttf"])


def font(path, size):
    return ImageFont.truetype(path, size)


def center_x(text, fnt):
    return (W - fnt.getlength(text)) / 2


# ---------------- Логотип ----------------
logo = "FlORiCa"
letter_colors = [SAGE, SAGE, CHARCOAL, CHARCOAL, SAGE, CHARCOAL, SAGE]
f_logo = font(SERIF, 104)
x = center_x(logo, f_logo)
y = 40
for ch, color in zip(logo, letter_colors):
    d.text((x, y), ch, font=f_logo, fill=color)
    x += f_logo.getlength(ch)

f_sub = font(SERIF, 34)
sub = "HoReCa"
d.text((center_x(sub, f_sub), 156), sub, font=f_sub, fill=CHARCOAL)

f_hosp = font(SANS, 22)
hosp = "H O S P I T A L I T Y"
d.text((center_x(hosp, f_hosp), 206), hosp, font=f_hosp, fill=GOLD)

d.line([(610, 244), (1090, 244)], fill=GOLD, width=3)

f_title = font(SANS, 28)
title = "Команда координаторов Florica"
d.text((center_x(title, f_title), 264), title, font=f_title, fill=CHARCOAL)

# ---------------- Пирамида (ступенчатая) ----------------
def rect(x0, y0, x1, y1, color):
    d.rectangle([x0, y0, x1, y1], fill=color)


# Тиер 1 — Саня (золото)
rect(600, 340, 1100, 620, GOLD)
f_name1 = font(SERIF, 46)
name1 = "Саня"
d.text((center_x(name1, f_name1), 405), name1, font=f_name1, fill=CHARCOAL)
f_role1 = font(SANS, 24)
role1 = "Основатель и владелец"
d.text((center_x(role1, f_role1), 475), role1, font=f_role1, fill=CHARCOAL)

# Тиер 2 — координаторы (шалфей)
rect(300, 680, 1400, 1080, SAGE)
coords = [
    ("Вася", "Оркестратор"),
    ("Маргарита", "Клиенты и дилеры"),
    ("Стелла", "PR-менеджер"),
    ("Эстель", "Дизайн / UI-UX"),
    ("Жора", "Безопасность"),
    ("Атлас", "Логистика"),
    ("Лекса", "Юрист"),
    ("Соломон", "Закупки"),
]
f_name2 = font(SANS, 28)
f_role2 = font(SANS, 18)
col_x = [437.5, 712.5, 987.5, 1262.5]
for i, (name, role) in enumerate(coords):
    row, col = divmod(i, 4)
    yy = 740 + row * 180
    xx = col_x[col]
    d.text((xx - f_name2.getlength(name) / 2, yy), name, font=f_name2, fill=IVORY)
    d.text((xx - f_role2.getlength(role) / 2, yy + 42), role, font=f_role2, fill=IVORY)

# Тиер 3 — AI-агенты (уголь)
rect(120, 1140, 1580, 1560, CHARCOAL)
f_head3 = font(SANS, 26)
head3 = "AI-агенты · 18 сервисов"
d.text((center_x(head3, f_head3), 1170), head3, font=f_head3, fill=GOLD)
f_agents = font(SANS, 19)
agents_lines = [
    "flowers_api · designer_agent · florist_agent · qa_agent",
    "procurement_agent · florica_logistics · b2b_account_manager",
    "content_manager · pr_smm_agent · smm_manager · uiux_designer",
    "analyst · community_manager · localization_agent",
    "legal_agent · economist · trust_safety · orchestrator",
]
for i, line in enumerate(agents_lines):
    yy = 1230 + i * 44
    d.text((center_x(line, f_agents), yy), line, font=f_agents, fill=IVORY)

# Подпись
f_footer = font(SANS, 20)
footer = "Платформа Florica © 2026 · Все права защищены"
d.text((center_x(footer, f_footer), 1620), footer, font=f_footer, fill=CHARCOAL)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "florica_pyramid.png")
img.save(out)
print("saved", out)
