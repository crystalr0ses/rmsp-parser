"""
Парсер сохранённой HTML-страницы Контур.Фокус (focus.kontur.ru/entity?query=...).

Достаёт: название, тип предприятия (ИП/ЮЛ + категория МСП), статус, ИНН, ОГРН/ОГРНИП, адрес.
Названия полей и формулировки значений совпадают с моделями IP/UL из rmsp-parser
(src/models/ip.py, src/models/ul.py), поэтому результат можно подставить в них как есть.

Зависимости: beautifulsoup4, lxml
Использование:  python kontur_parser.py <file.htm> [--json]
"""
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

from bs4 import BeautifulSoup

# те же формулировки, что в rmsp-parser
MSP_CATEGORIES = {
    "микропредприятие": "микропредприятие",
    "малое предприятие": "малое предприятие",
    "среднее предприятие": "среднее предприятие",
}


@dataclass
class Company:
    name: str = ""
    kind: str = ""        # ИП / ЮЛ
    category: str = ""    # микро / малое / среднее / не субъект МСП
    state: str = ""       # действующая / недействующая организация
    inn: str = ""
    ogrn: str = ""        # ОГРН (13) или ОГРНИП (15)
    address: str = ""


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").replace("\xa0", " ")).strip()


def parse_kontur(html: str) -> Company:
    soup = BeautifulSoup(html, "lxml")
    c = Company()

    # --- название: JSON из <script id="entity">, запасной вариант — <h1>
    ent = soup.find("script", id="entity")
    if ent and ent.string:
        try:
            c.name = _clean(json.loads(ent.string).get("name", ""))
        except json.JSONDecodeError:
            pass
    if not c.name:
        h1 = soup.find("h1")
        c.name = _clean(h1.get_text()) if h1 else ""

    # --- верхний блок сводки
    brief = soup.find("div", attrs={"data-field": re.compile(r"(ind|leg)?InfoContentFieldBrief")}) \
        or soup.find("div", class_="reactInjectedBrief")
    if brief is None:
        raise ValueError("Блок сводки не найден: это точно страница Контур.Фокус?")
    for t in brief(["style", "svg", "script"]):   # <button> не трогаем: категория МСП лежит внутри него
        t.decompose()
    # первые два блока сводки — статус и категория; дальше идёт реклама и реквизиты
    groups = [_clean(g.get_text(" ")) for g in brief.find_all("div", class_=re.compile(r"_group_"), recursive=False)]
    head = " ".join(groups[:2]).lower()
    text = _clean(brief.get_text(" | "))
    low = head

    # --- ИНН / ОГРН: по подписям в таблице, запасной вариант — regex
    for row in brief.find_all("tr"):
        cells = [_clean(td.get_text()) for td in row.find_all("td")]
        if len(cells) >= 2:
            if cells[0] == "ИНН":
                c.inn = re.sub(r"\D", "", cells[1])
            elif cells[0].startswith("ОГРН"):
                c.ogrn = re.sub(r"\D", "", cells[1])
    if not c.inn:
        m = re.search(r"ИНН\D{0,5}(\d{10}|\d{12})", text)
        c.inn = m.group(1) if m else ""
    if not c.ogrn:
        m = re.search(r"ОГРН(?:ИП)?\D{0,5}(\d{13}|\d{15})", text)
        c.ogrn = m.group(1) if m else ""

    # --- тип: 12 цифр ИНН / 15 цифр ОГРНИП — ИП; иначе юрлицо
    c.kind = "ИП" if len(c.inn) == 12 or len(c.ogrn) == 15 else "ЮЛ"

    # --- категория МСП (в сводке пишется слитно: «Микропредприятие»)
    c.category = "не субъект МСП"
    for key, val in MSP_CATEGORIES.items():
        if key in low or key.replace(" ", "") in low:
            c.category = val
            break

    # --- статус
    if any(w in low for w in ("ликвидир", "прекратил", "банкрот", "исключается", "недействующ")):
        c.state = "недействующая организация"
    elif "действующ" in low:
        c.state = "действующая организация"

    # --- адрес: микроразметка itemprop="address"
    addr = brief.find(attrs={"itemprop": "address"})
    c.address = _clean(addr.get_text()) if addr else ""
    return c


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    comp = parse_kontur(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if "--json" in sys.argv:
        print(json.dumps(asdict(comp), ensure_ascii=False, indent=2))
    else:
        for k, v in asdict(comp).items():
            print(f"{k:9}: {v}")