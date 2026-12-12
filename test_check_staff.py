"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity, k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def codes(found):
    """[(n, "U2 ..."), ...] → [(n, "U2"), ...]"""
    return [(n, why.split()[0]) for n, why in found]


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Uniqueness U2
def test_u2_same_id_different_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сараа", email="saraa.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_id_same_person_is_not_u2():
    # ижил хүн өөр огноотой мөр — U1 ч биш, U2 ч биш
    rows = rows_of(row(), row(updated_at="2026-04-01"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
def test_c1_required_empty_and_placeholders_found():
    rows = rows_of(row(email=""), row(lastname="   "), row(education="-"),
                   row(job_title="мэдээлэл байхгvй"))   # латин v-тэй алдаатай бичлэг
    assert codes(check_completeness(rows)) == [(2, "C1"), (3, "C1"), (4, "C1"), (5, "C1")]


def test_c2_optional_placeholder_found():
    rows = rows_of(row(ext_phone="0"), row(room="мэдээлэл байхгүй"), row(room=" "))
    assert codes(check_completeness(rows)) == [(2, "C2"), (3, "C2"), (4, "C2")]


def test_completeness_clean_row_and_empty_optional_not_counted():
    # ext_phone, room нь заавал биш — "" бол зөрчил биш
    rows = rows_of(row(), row(ext_phone="", room=""))
    assert check_completeness(rows) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email", ["a.b@example", "a.b@@example.edu", "a.bexample.edu", "a.b@example.edu."])
def test_v2_bad_email_format_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V2")]


@pytest.mark.parametrize("email", ["a@example.edu; info@example.edu", "a@example.edu,b@example.edu",
                                   "a@example.edu b@example.edu"])
def test_v3_multiple_emails_in_cell_found(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V3")]


@pytest.mark.parametrize("hire", ["2019/03/15", "15.03.2019", "2026-13-01"])
def test_v6_bad_hire_date_found(hire):
    assert codes(check_validity(rows_of(row(hire_date=hire)))) == [(2, "V6")]


def test_v7_hire_date_after_as_of_found_but_as_of_itself_ok():
    rows = rows_of(row(hire_date="2026-09-02"), row(hire_date="2026-09-01"))
    assert codes(check_validity(rows)) == [(2, "V7")]


def test_v4_v5_phone_and_room_format():
    rows = rows_of(row(ext_phone="123"), row(room="30a"), row(room="321а"))  # 3-р мөр: кирилл "а" — зөв
    assert codes(check_validity(rows)) == [(2, "V4"), (3, "V5")]


def test_validity_clean_row_and_missing_values_not_counted():
    # утгагүй утгыг Completeness тоолно — Validity давхар тоолохгүй
    rows = rows_of(row(), row(email="", ext_phone="0", room="-"))
    assert check_validity(rows) == []


# ------------------------------------------------------------------ Consistency
def test_s1_latin_letter_in_name_found():
    # "Tэмүүлэн": эхний T нь латин, нүдэнд ялгагдахгүй
    rows = rows_of(row(firstname="Tэмүүлэн"), row(lastname="Эpдэнэ"))
    assert codes(check_consistency(rows)) == [(2, "S1"), (3, "S1")]


def test_s2_extra_spaces_in_name_found():
    rows = rows_of(row(firstname=" Бат"), row(lastname="Номин  "), row(firstname="Бат  Эрдэнэ"))
    assert [c for _, c in codes(check_consistency(rows))].count("S2") == 3


@pytest.mark.parametrize("edu", ["MSc", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)"])
def test_s4_education_outside_list_found(edu):
    assert codes(check_consistency(rows_of(row(education=edu)))) == [(2, "S4")]


def test_s3_job_title_outside_list_found():
    assert codes(check_consistency(rows_of(row(job_title="Лаборант")))) == [(2, "S3")]


def test_consistency_clean_rows_not_counted():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ", firstname="Өлзий", education="Доктор",
                              job_title="Ахлах мэргэжилтэн"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_a2_reference_mismatch_found():
    rows = rows_of(row(unit_id="U99"), row(unit_id="U02"))  # U02 боловч нэр нь U01-ийнх
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A1"), (3, "A2")]


def test_accuracy_matching_reference_not_counted():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_record_found_boundary_minus_one_day():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-13"))
    assert codes(check_timeliness(rows)) == [(2, "T1"), (3, "T1")]


def test_t1_boundary_date_is_not_stale():
    # 2024-09-01 нь "< 2024-09-01" биш тул хуучирсан БИШ
    rows = rows_of(row(updated_at="2024-09-01"), row())
    assert check_timeliness(rows) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_returns_only_unique_combinations():
    rows = rows_of(row(), row(staff_id="S10002"), row(job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_shared_combinations_empty():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []
