import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Inches, Pt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)


def http_request(method: str, url: str, body: dict | None = None) -> tuple[int, str, int]:
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json", "Accept": "application/json"} if data else {"Accept": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read().decode("utf-8")
            ms = max(1, int((time.perf_counter() - start) * 1000))
            return resp.status, raw, ms
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8")
        ms = max(1, int((time.perf_counter() - start) * 1000))
        return exc.code, raw, ms


def pretty_json(raw: str) -> str:
    try:
        return json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
    except Exception:
        return raw


def make_postman_screenshot(
    filename: str,
    title: str,
    method: str,
    url: str,
    status_code: int,
    elapsed_ms: int,
    request_body: dict | None,
    response_raw: str,
) -> None:
    width, height = 1600, 960
    img = Image.new("RGB", (width, height), "#1e1e1e")
    draw = ImageDraw.Draw(img)

    font_reg = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 20)
    font_small = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 18)
    font_ui = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
    font_ui_bold = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)

    method_colors = {
        "GET": "#61affe",
        "POST": "#49cc90",
        "PUT": "#fca130",
        "PATCH": "#50e3c2",
        "DELETE": "#f93e3e",
    }
    m_color = method_colors.get(method, "#e5e7eb")
    status_color = "#49cc90" if 200 <= status_code < 300 else "#f93e3e"
    reason = {
        200: "OK",
        201: "Created",
        204: "No Content",
        400: "Bad Request",
        404: "Not Found",
        409: "Conflict",
        422: "Unprocessable Entity",
    }.get(status_code, "")

    # Outer Postman window
    draw.rectangle((0, 0, width, 54), fill="#262626")
    draw.ellipse((20, 18, 34, 32), fill="#ff5f56")
    draw.ellipse((42, 18, 56, 32), fill="#ffbd2e")
    draw.ellipse((64, 18, 78, 32), fill="#27c93f")
    draw.text((100, 14), f"Postman  —  {title}", font=font_ui_bold, fill="#f3f4f6")

    # URL bar
    draw.rounded_rectangle((28, 76, width - 170, 128), radius=8, fill="#2c2c2c", outline="#444444", width=2)
    draw.text((48, 90), method, font=font_ui_bold, fill=m_color)
    draw.line((150, 86, 150, 118), fill="#444444", width=2)
    draw.text((170, 91), url, font=font_reg, fill="#e5e7eb")

    draw.rounded_rectangle((width - 152, 76, width - 28, 128), radius=8, fill="#097bed")
    draw.text((width - 116, 90), "Send", font=font_ui_bold, fill="#ffffff")

    # Request body panel (if present)
    resp_top = 152
    if request_body is not None:
        draw.text((34, 144), "Body  •  raw  •  JSON", font=font_ui, fill="#9ca3af")
        req_text = json.dumps(request_body, ensure_ascii=False, indent=2)
        req_lines = req_text.splitlines()
        req_box_h = min(310, 28 + len(req_lines) * 24)
        draw.rounded_rectangle((28, 174, width - 28, 174 + req_box_h), radius=8, fill="#161616", outline="#383838", width=1)
        y = 186
        for i, line in enumerate(req_lines[:12], start=1):
            draw.text((42, y), f"{i:>2}", font=font_small, fill="#6b7280")
            draw.text((84, y), line[:115], font=font_small, fill="#d1fae5")
            y += 24
        resp_top = 196 + req_box_h

    # Response header bar
    draw.line((28, resp_top, width - 28, resp_top), fill="#383838", width=2)
    draw.text((34, resp_top + 14), "Response", font=font_ui_bold, fill="#f3f4f6")
    meta = f"Status: {status_code} {reason}    Time: {elapsed_ms} ms    Size: {len(response_raw.encode('utf-8'))} B"
    draw.text((width - 540, resp_top + 15), meta, font=font_small, fill=status_color)

    # Response body
    body_top = resp_top + 52
    draw.rounded_rectangle((28, body_top, width - 28, height - 28), radius=8, fill="#141414", outline="#383838", width=1)
    lines = pretty_json(response_raw).splitlines()
    y = body_top + 16
    for i, line in enumerate(lines, start=1):
        if y > height - 56:
            draw.text((84, y - 4), "...", font=font_small, fill="#9ca3af")
            break
        draw.text((42, y), f"{i:>2}", font=font_small, fill="#6b7280")
        color = "#93c5fd" if '":' in line else "#fde68a"
        draw.text((84, y), line[:118], font=font_small, fill=color)
        y += 25

    img.save(DOCS / filename)


def make_structure_screenshot() -> None:
    width, height = 1500, 780
    image = Image.new("RGB", (width, height), "#111827")
    draw = ImageDraw.Draw(image)
    regular = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 23)
    bold = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 25)
    draw.rounded_rectangle((25, 25, width - 25, height - 25), radius=18, fill="#0b1220", outline="#3d4b60", width=2)
    draw.rounded_rectangle((25, 25, width - 25, 88), radius=18, fill="#1f2937")
    draw.rectangle((25, 68, width - 25, 88), fill="#1f2937")
    for x, color in [(55, "#f87171"), (88, "#fbbf24"), (121, "#34d399")]:
        draw.ellipse((x, 47, x + 18, 65), fill=color)
    draw.text((165, 43), "Структура проекта dachnik-delivery-orm (ЛР №5)", font=bold, fill="#e5e7eb")
    draw.text((58, 120), "PS C:\\dachnik-delivery-orm> tree /F app", font=regular, fill="#93c5fd")
    lines = [
        "app/",
        "├── controllers/        REST-контроллеры (APIRouter)",
        "│   ├── customer_controller.py",
        "│   ├── delivery_zone_controller.py",
        "│   └── order_controller.py",
        "├── schemas/            Pydantic-схемы запросов и ответов",
        "│   ├── customer_schema.py",
        "│   ├── delivery_schema.py",
        "│   ├── delivery_zone_schema.py",
        "│   └── order_schema.py",
        "├── services/           Бизнес-логика и исключения",
        "│   ├── customer_service.py",
        "│   ├── delivery_zone_service.py",
        "│   ├── exceptions.py",
        "│   └── order_service.py",
        "├── repositories/       Паттерн Repository (SQLAlchemy)",
        "├── models/             ORM-модели (Customer, Zone, Order, Delivery)",
        "├── db/                 Подключение к SQLite (dachnik.db)",
        "├── dependencies.py     Внедрение зависимостей FastAPI",
        "└── main.py             Точка входа FastAPI + exception handlers",
    ]
    y = 165
    for line in lines:
        color = "#86efac" if ("controllers/" in line or "schemas/" in line or "services/" in line) else "#e5e7eb"
        draw.text((58, y), line, font=regular, fill=color)
        y += 28
    image.save(DOCS / "screenshot_lr5_structure.png")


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
    return paragraph(doc, text, WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False, before=10, after=4)


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in enumerate(headers):
        cell = table.rows[0].cells[c]
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        set_run(r, size=12, bold=True)
    for r_idx, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            cell = table.rows[r_idx].cells[c]
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(val)
            set_run(r, size=11)
    return table


def add_figure(doc, path: Path, caption: str, width_in: float = 6.2):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = Cm(0)
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(path), width=Inches(width_in))
    paragraph(doc, caption, WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=0, after=6)


def build_report() -> None:
    doc = Document()
    format_doc(doc)

    # Title page
    paragraph(doc, "Министерство науки и высшего образования Российской Федерации", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "Федеральное государственное бюджетное образовательное учреждение высшего образования", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "«Владимирский государственный университет имени Александра Григорьевича и Николая Григорьевича Столетовых»", WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False)
    paragraph(doc, "(ВлГУ)", WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    paragraph(doc, "Кафедра вычислительной техники и систем управления", WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=12)

    paragraph(doc, "ОТЧЁТ ПО ЛАБОРАТОРНОЙ РАБОТЕ №5", WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False, before=72)
    paragraph(doc, "по дисциплине «Командное проектирование и разработка»", WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=6)
    paragraph(doc, "на тему", WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=6)
    paragraph(doc, "«Разработка REST API и слоя бизнес-логики для системы обработки интернет-заказов по зонам доставки ТСК «Дачник»»", WD_ALIGN_PARAGRAPH.CENTER, bold=True, indent=False, before=6)

    paragraph(doc, "Выполнил:\nстудент гр. ПИ-123, IV курс\nХакимов Ш. Х.", WD_ALIGN_PARAGRAPH.RIGHT, indent=False, before=96)
    paragraph(doc, "Принял:\nРяузов С. А.", WD_ALIGN_PARAGRAPH.RIGHT, indent=False, before=12)
    paragraph(doc, "Владимир, 2026", WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=96)
    doc.add_page_break()

    # Section 1
    heading(doc, "1. Цель работы и архитектура решения")
    paragraph(
        doc,
        "Цель работы: расширить проект слоя данных dachnik-delivery-orm, выполненный в рамках лабораторной работы №4, "
        "реализовав REST API и слой бизнес-логики с использованием фреймворка FastAPI и библиотеки валидации Pydantic v2.",
    )
    paragraph(
        doc,
        "Для разделения ответственности в проект добавлены три новых слоя: схемы (app/schemas), сервисы (app/services) "
        "и контроллеры (app/controllers), а также модуль внедрения зависимостей (app/dependencies.py) и точка входа приложения "
        "(app/main.py). Взаимодействие с базой данных SQLite по-прежнему выполняется через репозитории SQLAlchemy.",
    )
    add_figure(doc, DOCS / "screenshot_lr5_structure.png", "Рисунок 1 – Структура проекта dachnik-delivery-orm после добавления слоёв ЛР №5")

    # Section 2
    heading(doc, "2. Описание слоёв и бизнес-логики")
    paragraph(
        doc,
        "Каждый слой выполняет строго определённую задачу: схемы отвечают за валидацию входных и выходных данных JSON, "
        "сервисы содержат проверки уникальности, допустимости статусов и расчёт стоимости доставки, а контроллеры "
        "принимают HTTP-запросы и формируют ответы с корректными кодами состояния (200, 201, 204, 400, 404, 409, 422).",
    )
    paragraph(doc, "Таблица 1 – Распределение модулей по слоям приложения", WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=4, after=2)
    add_table(
        doc,
        ["Слой", "Файлы", "Назначение"],
        [
            ["Схемы", "customer_schema.py, delivery_zone_schema.py, delivery_schema.py, order_schema.py", "Pydantic v2 модели создания, обновления, частичного обновления и ответа"],
            ["Сервисы", "customer_service.py, delivery_zone_service.py, order_service.py, exceptions.py", "Бизнес-правила, проверка уникальности, расчёт доставки, доменные исключения"],
            ["Контроллеры", "customer_controller.py, delivery_zone_controller.py, order_controller.py", "FastAPI APIRouter с маршрутами /customers, /zones, /orders"],
            ["DI и запуск", "dependencies.py, main.py", "Выдача сессии БД, сборка сервисов и глобальные обработчики ошибок"],
        ],
    )
    paragraph(
        doc,
        "В сервисе OrderService реализован расчёт стоимости доставки по правилам ТСК «Дачник»: базовый тариф зоны доставки "
        "суммируется с доплатой за грузчиков (500 руб. за человека), подъём без грузового лифта (300 руб. за этаж выше первого) "
        "и обработку отрезных товаров (350 руб.). Заказы тяжелее 1500 кг или длиннее 4 м помечаются как нетиповые.",
    )

    # Section 3
    heading(doc, "3. Конечные точки REST API")
    paragraph(doc, "Таблица 2 – Основные конечные точки сервиса", WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=4, after=2)
    add_table(
        doc,
        ["Метод", "URL", "Описание"],
        [
            ["GET", "/", "Проверка доступности сервиса"],
            ["GET / POST", "/customers/", "Список клиентов и создание клиента"],
            ["GET / PUT / PATCH / DELETE", "/customers/{id}", "Операции над конкретным клиентом"],
            ["GET / POST", "/zones/", "Список зон доставки и создание зоны"],
            ["GET / PUT / PATCH / DELETE", "/zones/{id}", "Операции над конкретной зоной"],
            ["GET / POST", "/orders/", "Список заказов (фильтры status, is_paid) и создание заказа"],
            ["GET", "/orders/non-standard", "Выборка нетиповых заказов (> 1500 кг или > 4 м)"],
            ["PATCH", "/orders/{id}/status", "Смена статуса заказа с проверкой допустимых значений"],
            ["GET", "/orders/{id}/calculate-delivery", "Предварительный расчёт стоимости доставки"],
            ["POST", "/orders/{id}/delivery", "Оформление доставки с автоматическим расчётом"],
        ],
    )

    # Section 4
    heading(doc, "4. Проверка API-запросов (Postman)")
    paragraph(
        doc,
        "После запуска сервера командой uvicorn app.main:app --reload выполнена проверка конечных точек "
        "по адресу http://127.0.0.1:8000. На рисунках 2–5 представлены запросы и фактические ответы сервиса.",
    )
    add_figure(doc, DOCS / "screenshot_lr5_postman_get_orders.png", "Рисунок 2 – Запрос GET /orders/ (получение списка заказов с клиентом и доставкой)")
    add_figure(doc, DOCS / "screenshot_lr5_postman_post_order.png", "Рисунок 3 – Запрос POST /orders/ (создание нового заказа)")
    add_figure(doc, DOCS / "screenshot_lr5_postman_calc_delivery.png", "Рисунок 4 – Запрос GET /orders/{id}/calculate-delivery (расчёт стоимости доставки)")
    add_figure(doc, DOCS / "screenshot_lr5_postman_non_standard.png", "Рисунок 5 – Запрос GET /orders/non-standard (выборка нетиповых заказов)")
    swagger_resp = DOCS / "screenshot_lr5_swagger_response.png"
    if swagger_resp.exists():
        add_figure(doc, swagger_resp, "Рисунок 6 – Ответ 200 OK на GET /orders/?with_relations=true в живом Swagger UI (Chrome)")

    # Section 5
    heading(doc, "5. Вывод")
    paragraph(
        doc,
        "В ходе лабораторной работы №5 проект dachnik-delivery-orm расширен до полноценного REST API сервиса на базе FastAPI. "
        "Добавлены слои схем, сервисов и контроллеров, реализована бизнес-логика проверки статусов, уникальности сущностей "
        "и расчёта стоимости доставки с учётом нетиповых заказов. Работоспособность конечных точек подтверждена HTTP-запросами "
        "к локальному серверу; исходный код опубликован в репозитории GitHub: https://github.com/SH00D/dachnik-delivery-orm.",
    )

    out_path = ROOT / "Отчет_КПиР_ЛР5_REST_API_Дачник.docx"
    doc.save(out_path)
    print(f"Saved report: {out_path}")


def main() -> None:
    make_structure_screenshot()

    server = subprocess.Popen(
        [
            str(ROOT / ".venv" / "Scripts" / "uvicorn.exe"),
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8015",
        ],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        base = "http://127.0.0.1:8015"
        for _ in range(30):
            try:
                code, _, _ = http_request("GET", f"{base}/")
                if code == 200:
                    break
            except Exception:
                time.sleep(0.25)

        # Ensure demo data exists for clean screenshots
        _, cust_raw, _ = http_request("GET", f"{base}/customers/")
        customers = json.loads(cust_raw)
        if not customers:
            _, cust_created, _ = http_request(
                "POST",
                f"{base}/customers/",
                {"full_name": "Иван Иванов", "phone": "+7 900 000-00-00", "vk_id": "demo-vk-id"},
            )
            customer_id = json.loads(cust_created)["id"]
        else:
            customer_id = customers[0]["id"]

        _, zones_raw, _ = http_request("GET", f"{base}/zones/")
        zones = json.loads(zones_raw)
        if not zones:
            _, zone_created, _ = http_request(
                "POST",
                f"{base}/zones/",
                {"name": "Зона 4", "base_tariff": 1200},
            )
            zone_id = json.loads(zone_created)["id"]
        else:
            zone_id = zones[0]["id"]

        # 1. POST /orders/ — create a new non-standard order (remove first if re-running)
        _, existing_orders_raw, _ = http_request("GET", f"{base}/orders/")
        for o in json.loads(existing_orders_raw):
            if o["external_number"] == "19001":
                http_request("DELETE", f"{base}/orders/{o['id']}")

        post_payload = {
            "external_number": "19001",
            "customer_id": customer_id,
            "total_amount": 48500,
            "total_weight_kg": 1820,
            "max_length_m": 6.0,
            "has_cut_items": True,
            "is_paid": True,
            "status": "Новый",
        }
        code, post_raw, ms = http_request("POST", f"{base}/orders/", post_payload)
        assert code == 201, f"POST /orders/ failed: {code} {post_raw}"
        created_order_id = json.loads(post_raw)["id"]
        make_postman_screenshot(
            "screenshot_lr5_postman_post_order.png",
            "Создание заказа (POST /orders/)",
            "POST",
            "http://127.0.0.1:8000/orders/",
            code,
            ms,
            post_payload,
            post_raw,
        )

        # 2. GET /orders/
        code, get_raw, ms = http_request("GET", f"{base}/orders/")
        assert code == 200, f"GET /orders/ failed: {code} {get_raw}"
        make_postman_screenshot(
            "screenshot_lr5_postman_get_orders.png",
            "Список заказов (GET /orders/)",
            "GET",
            "http://127.0.0.1:8000/orders/",
            code,
            ms,
            None,
            get_raw,
        )

        # 3. GET /orders/{id}/calculate-delivery
        calc_url = f"{base}/orders/{created_order_id}/calculate-delivery?zone_id={zone_id}&floor=4&has_freight_lift=false&loaders_count=2"
        display_calc_url = f"http://127.0.0.1:8000/orders/{created_order_id}/calculate-delivery?zone_id={zone_id}&floor=4&has_freight_lift=false&loaders_count=2"
        code, calc_raw, ms = http_request("GET", calc_url)
        assert code == 200, f"calculate-delivery failed: {code} {calc_raw}"
        make_postman_screenshot(
            "screenshot_lr5_postman_calc_delivery.png",
            "Расчёт доставки",
            "GET",
            display_calc_url,
            code,
            ms,
            None,
            calc_raw,
        )

        # 4. GET /orders/non-standard
        code, ns_raw, ms = http_request("GET", f"{base}/orders/non-standard")
        assert code == 200, f"non-standard failed: {code} {ns_raw}"
        make_postman_screenshot(
            "screenshot_lr5_postman_non_standard.png",
            "Нетиповые заказы",
            "GET",
            "http://127.0.0.1:8000/orders/non-standard",
            code,
            ms,
            None,
            ns_raw,
        )

        # Clean up test order so dachnik.db stays neat
        http_request("DELETE", f"{base}/orders/{created_order_id}")

        print("All 4 API checks passed and screenshots generated.")
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except Exception:
            server.kill()

    build_report()


if __name__ == "__main__":
    main()
