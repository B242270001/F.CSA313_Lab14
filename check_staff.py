#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date, datetime

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------ толь (DATA_DICTIONARY.md)
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # 2 жил: updated_at < 2024-09-01 бол хуучирсан

# "байхгүй"-г гарнаас латин v/y-ээр бичсэн хувилбарыг ч барина (толь: "буруу үсгээр бичигдсэн")
_NO_INFO = re.compile(r"мэдээлэл\s+байхг[үvy]й", re.IGNORECASE)
_CYR_NAME = re.compile(r"[А-ЯЁӨҮа-яёөү]+(?:-[А-ЯЁӨҮа-яёөү]+)*")
_EMAIL = re.compile(r"[^@\s]+@[^@\s.]+(?:\.[^@\s.]+)+")
_MULTI_SEP = re.compile(r"[,;\s]+")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def is_missing(value):
    """Хоосон, зөвхөн зайтай, '-', '0', 'мэдээлэл байхгүй' → утгагүй (орлуулагч) утга."""
    v = value.strip()
    return v in ("", "-", "0") or bool(_NO_INFO.fullmatch(v))


def parse_date(value):
    """YYYY-MM-DD хэлбэртэй БӨГӨӨД бодит огноо бол date, эс бөгөөс None."""
    if not _DATE.fullmatch(value):
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:                    # 2026-13-01 гэх мэт
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 яг ижил мөр; U2 нэг staff_id өөр овог/нэртэй хүнд (доод мөр нь зөрчил)."""
    found = []
    seen = set()
    owner = {}                            # staff_id -> анх гарсан (овог, нэр)
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
        person = (r["lastname"].strip(), r["firstname"].strip())
        sid = r["staff_id"]
        if sid in owner and owner[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        owner.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 заавал талбар утгагүй; C2 заавал биш талбарт орлуулагч утга."""
    found = []
    for n, r in rows:
        for col in REQUIRED:
            if is_missing(r[col]):
                found.append((n, f"C1 {col} утгагүй ({r[col]!r})"))
        for col in OPTIONAL:
            # хоосон "" нь заавал биш талбарт зөвшөөрөгдөнө; орлуулагч утга л зөрчил
            if r[col] != "" and is_missing(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж. Утга БАЙГАА үед л шалгана (утгагүйг Completeness тоолсон)."""
    found = []
    for n, r in rows:
        if not is_missing(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))
        email = r["email"].strip()
        if not is_missing(email):
            parts = [p for p in _MULTI_SEP.split(email) if p]
            if len(parts) > 1:
                found.append((n, f"V3 нэг нүдэнд {len(parts)} email ({email!r})"))
            elif not _EMAIL.fullmatch(email):
                found.append((n, f"V2 email формат ({email!r})"))
        phone = r["ext_phone"]
        if phone != "" and not is_missing(phone) and not re.fullmatch(r"\d{4}", phone):
            found.append((n, f"V4 ext_phone 4 оронтой биш ({phone!r})"))
        room = r["room"]
        if room != "" and not is_missing(room) and not re.fullmatch(r"\d{3}[а-яёөү]?", room):
            found.append((n, f"V5 room формат ({room!r})"))
        hire = r["hire_date"]
        if not is_missing(hire):
            d = parse_date(hire)
            if d is None:
                found.append((n, f"V6 hire_date формат/огноо буруу ({hire!r})"))
            elif d > AS_OF:
                found.append((n, f"V7 hire_date as-of-оос хойш ({hire})"))
        upd = r["updated_at"]
        if not is_missing(upd) and parse_date(upd) is None:
            found.append((n, f"V8 updated_at формат/огноо буруу ({upd!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """S1 нэрэнд кирилл бус үсэг; S2 нэрэнд илүү зай; S3 job_title, S4 education жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_missing(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"S2 {col} илүү зайтай ({v!r})"))
            if not _CYR_NAME.fullmatch(v.strip()):
                odd = "".join(sorted({c for c in v.strip() if not _CYR_NAME.fullmatch(c) and c != "-"}))
                found.append((n, f"S1 {col} кирилл бус тэмдэгт {odd!r} ({v!r})"))
        if not is_missing(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"S3 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
        if not is_missing(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"S4 education жагсаалтаас гадуур ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id лавлахад байхгүй; A2 unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if is_missing(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад байхгүй ({uid!r})"))
        elif not is_missing(name) and name != units[uid]:
            found.append((n, f"A2 {uid} нэр зөрүүтэй: {name!r} ≠ {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). Огноо буруу бол Validity-д."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан ({r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
