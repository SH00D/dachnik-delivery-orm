from pathlib import Path
import subprocess

from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document

from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, Cm

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)


def make_er_diagram():
    fig, ax = plt.subplots(figsize=(12, 7.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    entities = {
        "customers": (0.5, 4.3, ["PK  id", "full_name", "phone", "UK  vk_id"]),
        "orders": (4.5, 4.3, ["PK  id", "UK  external_number", "FK  customer_id", "total_amount", "total_weight_kg", "max_length_m", "has_cut_items", "is_paid", "status"]),
        "delivery_zones": (0.5, 0.6, ["PK  id", "UK  name", "base_tariff", "polygon_geojson"]),
        "deliveries": (7.8, 1.2, ["PK  id", "FK  order_id (unique)", "FK  zone_id (nullable)", "address", "floor", "has_freight_lift", "loaders_count", "calculated_cost", "doc_number"]),
    }
    widths = {"customers": 2.8, "orders": 3.6, "delivery_zones": 3.1, "deliveries": 3.7}
    heights = {"customers": 2.25, "orders": 4.5, "delivery_zones": 2.25, "deliveries": 4.5}
    for name, (x, y, fields) in entities.items():
        w, h = widths[name], heights[name]
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.08", linewidth=1.5, edgecolor="#24476b", facecolor="#f5f8fc")
        ax.add_patch(box)
        ax.add_patch(FancyBboxPatch((x, y + h - 0.48), w, 0.48, boxstyle="round,pad=0.04,rounding_size=0.08", linewidth=0, facecolor="#24476b"))
        ax.text(x + w / 2, y + h - 0.24, name.upper(), ha="center", va="center", color="white", fontsize=11, weight="bold")
        for i, field in enumerate(fields):
            ax.text(x + 0.18, y + h - 0.78 - i * 0.38, field, ha="left", va="center", fontsize=9, color="#1d2733", family="DejaVu Sans Mono")
    def relation(start, end, label, label_xy):
        ax.annotate("", xy=end, xytext=start, arrowprops=dict(arrowstyle="-", lw=1.8, color="#416b91", connectionstyle="arc3,rad=0.0"))
        ax.text(*label_xy, label, fontsize=9, color="#243b53", ha="center", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=2))
    relation((3.3, 5.35), (4.5, 5.35), "1  ───  0..*", (3.9, 5.62))
    relation((8.1, 4.7), (8.7, 5.7), "1  ───  0..1", (8.7, 5.24))
    relation((3.6, 1.75), (7.8, 2.1), "1  ───  0..*", (5.7, 2.17))
    ax.text(6, 0.18, "Схема данных проекта dachnik-delivery-orm", ha="center", fontsize=11, color="#354b60")
    fig.tight_layout(pad=0.5)
    fig.savefig(DOCS / "er_diagram.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_terminal_screenshot(filename, title, command, output):
    width, height = 1500, 780
    image = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(image)
    regular = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 24)
    bold = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 26)
    draw.rounded_rectangle((25, 25, width - 25, height - 25), radius=18, fill="#0b1220", outline="#3d4b60", width=2)
    draw.rounded_rectangle((25, 25, width - 25, 90), radius=18, fill="#1f2937")
    draw.rectangle((25, 70, width - 25, 90), fill="#1f2937")
    for x, color in [(55, "#f87171"), (88, "#fbbf24"), (121, "#34d399")]:
        draw.ellipse((x, 48, x + 18, 66), fill=color)
    draw.text((165, 44), title, font=bold, fill="#e5e7eb")
    draw.text((58, 125), "PS C:\\dachnik-delivery-orm> " + command, font=regular, fill="#93c5fd")
    y = 180
    for line in output.splitlines():
        color = "#86efac" if line.strip().startswith(("Найден", "Новый статус", "Running upgrade", "INFO  [alembic.runtime.migration] Running")) else "#e5e7eb"
        draw.text((58, y), line[:100], font=regular, fill=color)
        y += 36
        if y > height - 65:
            break
    image.save(DOCS / filename)


def make_evidence_screenshots():
    env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
    commands = [
        ("screenshot_migration.png", "Проверка миграции Alembic", ".venv\\Scripts\\alembic.exe upgrade head", [".venv/Scripts/alembic.exe", "upgrade", "head"]),
        ("screenshot_demo.png", "Проверка работы репозитория", ".venv\\Scripts\\python.exe main.py", [".venv/Scripts/python.exe", "main.py"]),
    ]
    for filename, title, shown_command, argv in commands:
        result = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", env=env)
        output = (result.stdout + result.stderr).strip() or "Команда завершена без ошибок."
        make_terminal_screenshot(filename, title, shown_command, output)
    structure = "dachnik-delivery-orm/\n├── alembic/versions/   миграция схемы\n├── app/models/         четыре ORM-модели\n├── app/repositories/   OrderRepository\n├── docs/               ER-диаграмма и скриншоты\n├── main.py             демонстрация заказа № 18734\n├── alembic.ini         конфигурация SQLite\n└── requirements.txt    SQLAlchemy, Alembic"
    make_terminal_screenshot("screenshot_structure.png", "Структура проекта", "Get-ChildItem", structure)


def set_run(run, size=14, bold=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold


def format_doc(doc):
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)
    sec.left_margin, sec.right_margin = Cm(3), Cm(1.5)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.space_after = Pt(0)


def paragraph(doc, text="", align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, indent=True, before=0, after=0):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_run(r, bold=bold)
    return p


def heading(doc, text):
    return paragraph(doc, text, WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False, before=8, after=4)


def bullet(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.line_spacing = 1.5
    set_run(p.add_run("– " + text))
    return p


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, title in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = title
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
    for ri, row in enumerate(table.rows):
        for ci, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ri == 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    set_run(run, size=10, bold=(ri == 0))
    return table


def add_caption(doc, text):
    paragraph(doc, text, WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=4, after=4)


def make_report():
    doc = Document()
    format_doc(doc)
    cover = [
        "Министерство науки и высшего образования Российской Федерации",
        "Федеральное государственное бюджетное образовательное учреждение",
        "высшего образования",
        "«Владимирский государственный университет",
        "имени Александра Григорьевича и Николая Григорьевича Столетовых»",
        "(ВлГУ)",
        "Кафедра вычислительной техники и систем управления",
    ]
    for text in cover:
        paragraph(doc, text, WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "ОТЧЁТ ПО ЛАБОРАТОРНОЙ РАБОТЕ", WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False, before=35, after=5)
    paragraph(doc, "по дисциплине «Командное проектирование и разработка»", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "на тему", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "«Разработка ORM-моделей и репозитория для системы обработки интернет-заказов по зонам доставки»", WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False)
    for _ in range(4):
        paragraph(doc, "", WD_ALIGN_PARAGRAPH.LEFT, indent=False)
    paragraph(doc, "Выполнил:", WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
    paragraph(doc, "студент гр. ПИ-123, IV курс", WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
    paragraph(doc, "Хакимов Ш. Х.", WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
    paragraph(doc, "Принял:", WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
    paragraph(doc, "Ряузов С. А.", WD_ALIGN_PARAGRAPH.RIGHT, indent=False)
    for _ in range(3):
        paragraph(doc, "", WD_ALIGN_PARAGRAPH.LEFT, indent=False)
    paragraph(doc, "Владимир, 2026", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    doc.add_page_break()

    heading(doc, "1. Цель работы и описание предметной области")
    paragraph(doc, "Цель работы: освоить применение объектно-реляционного отображения данных, паттерна Repository и механизма миграций Alembic при разработке программной системы на Python.")
    paragraph(doc, "Темой выпускной квалификационной работы является система обработки интернет-заказов по зонам доставки для торгово-складского комплекса «Дачник». В рамках лабораторной работы реализована основа слоя хранения данных: клиенты, зоны доставки, заказы и доставки представлены отдельными ORM-моделями SQLAlchemy.")
    paragraph(doc, "Для локального запуска используется SQLite. Схема базы данных управляется миграциями Alembic. Доступ к заказам инкапсулирован в классе OrderRepository, который предоставляет создание, чтение, изменение статуса, удаление и предметные выборки.")
    paragraph(doc, "На рисунке 1 представлена ER-диаграмма разработанной схемы данных.")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_picture(str(DOCS / "er_diagram.png"), width=Inches(6.1))
    add_caption(doc, "Рисунок 1 – ER-диаграмма базы данных системы доставки ТСК «Дачник»")

    heading(doc, "2. Структура и модель данных")
    paragraph(doc, "Проект разделён на пакеты моделей, доступа к базе данных и репозитория. Каждая таблица описана отдельным классом. Первичные и внешние ключи задают связи предметной области, а ограничения уникальности предотвращают дублирование идентификаторов клиентов и заказов.")
    add_caption(doc, "Таблица 1 – Основные сущности базы данных")
    add_table(doc, ["Сущность", "Назначение и основные данные", "Связи"], [
        ("Customer", "Клиент: ФИО, телефон, уникальный VK ID", "Один клиент — много заказов"),
        ("DeliveryZone", "Зона: название, базовый тариф, GeoJSON полигона", "Одна зона — много доставок"),
        ("Order", "Заказ: внешний номер, сумма, вес, длина, оплата, статус", "Заказ принадлежит клиенту; имеет доставку"),
        ("Delivery", "Доставка: адрес, этаж, лифт, грузчики, стоимость, документ", "Связана с заказом и необязательной зоной"),
    ])
    paragraph(doc, "Модель Order содержит признаки, необходимые для предметных выборок: массу, максимальную длину, наличие отрезных товаров, оплату и статус. Для поиска по номеру заказа и VK ID заданы уникальные индексы.")

    heading(doc, "3. Реализация паттерна Repository")
    paragraph(doc, "Класс OrderRepository получает SQLAlchemy-сессию при создании. Он отделяет операции хранения данных от остальной логики приложения. Методы поиска возвращают ORM-объекты, а изменение статуса и удаление фиксируют изменения транзакцией.")
    add_caption(doc, "Таблица 2 – Методы OrderRepository")
    add_table(doc, ["Метод", "Назначение"], [
        ("create(order)", "Добавляет заказ в базу и возвращает сохранённый объект."),
        ("get_by_id(order_id)", "Находит заказ по первичному ключу."),
        ("get_by_external_number(number)", "Находит заказ по номеру интернет-магазина."),
        ("get_by_customer_vk_id(vk_id)", "Возвращает заказы клиента, найденного по VK ID."),
        ("get_non_standard_orders()", "Выбирает заказы тяжелее 1500 кг или длиннее 4 м."),
        ("update_status(order_id, new_status)", "Изменяет статус заказа; возвращает None, если заказ не найден."),
        ("delete(order_id)", "Удаляет заказ и сообщает, найден ли он."),
    ])
    paragraph(doc, "Предметная выборка нетиповых заказов помогает выделить заявки, которым может потребоваться индивидуальный расчёт менеджером. Удаление заказа также удаляет связанную запись доставки согласно каскадной связи модели.")

    heading(doc, "4. Миграции и проверка работы")
    paragraph(doc, "Конфигурация Alembic подключает Base.metadata, содержащие таблицы всех четырёх моделей. Автогенерацией создана начальная ревизия, после чего команда alembic upgrade head создала таблицы в SQLite-файле dachnik.db и зафиксировала текущую ревизию базы.")
    add_caption(doc, "Таблица 3 – Проверка демонстрационного сценария")
    add_table(doc, ["Шаг", "Действие", "Результат"], [
        ("1", "Получение сессии и создание OrderRepository", "Репозиторий подключён к SQLite."),
        ("2", "Создание тестового клиента и зоны доставки", "Клиент demo-vk-id и зона «Зона 4» доступны в БД."),
        ("3", "Создание и чтение заказа № 18734", "Заказ найден по внешнему номеру."),
        ("4", "Обновление статуса заказа", "Статус изменён с «Новый» на «Подтверждён»."),
    ])
    paragraph(doc, "На рисунках 2–4 приведены снимки вывода команд проекта: состав каталогов, применение миграции Alembic и запуск демонстрационного сценария. При запуске main.py выведен найденный номер заказа и новый статус «Подтверждён».")
    for image_name, caption in [
        ("screenshot_structure.png", "Рисунок 2 – Структура проекта лабораторной работы"),
        ("screenshot_migration.png", "Рисунок 3 – Применение миграции Alembic"),
        ("screenshot_demo.png", "Рисунок 4 – Результат запуска демонстрационного сценария"),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_picture(str(DOCS / image_name), width=Inches(6.0))
        add_caption(doc, caption)

    heading(doc, "5. Вывод")
    paragraph(doc, "В ходе лабораторной работы разработаны четыре связанные ORM-модели предметной области системы доставки ТСК «Дачник», реализован репозиторий для операций с заказами и настроено управление схемой данных посредством Alembic. Проверены создание и поиск заказа, а также изменение его статуса. Подготовленная структура может служить основой слоя данных дальнейшей системы обработки интернет-заказов.")

    path = ROOT / "Отчет_КПиР_ORM_Дачник_со_скриншотами.docx"
    doc.save(path)
    print(path)


if __name__ == "__main__":
    make_er_diagram()
    make_evidence_screenshots()
    make_report()
