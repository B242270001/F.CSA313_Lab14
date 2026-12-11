"""
Туршилт: AI-д ЗӨВХӨН кодыг (docstring-гүй) өгч бичүүлсэн тестүүд
(Claude, claude-opus-5-5, 2026-12-11). Спецификаци байхгүй тул AI одоогийн
кодын үйлдлийг "зөв" гэж үзсэн.

АНХААР: эдгээр нь Starter (засахаас өмнөх) validators.py-ийн үйлдлийг баталгаажуулна.
pyproject.toml-ийн testpaths-д ороогүй — зассан кодын эсрэг унах нь хүлээгдэж буй үр дүн.
"""
import pytest

from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email", ["user@example.com", "a@b", "@example.com", "a@@b.com", "a@.com"])
def test_strings_with_at_sign_are_valid(email):
    assert is_valid_email(email) is True


def test_string_without_at_sign_is_invalid():
    assert is_valid_email("user.example.com") is False


def test_test_com_domain_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_uppercase_test_com_is_accepted():
    # endswith() нь том/жижиг үсэг ялгадаг
    assert is_valid_email("USER@TEST.COM") is True


@pytest.mark.parametrize("pw,expected", [
    ("", "weak"), ("abc1234", "weak"),
    ("abcdefgh", "medium"), ("12345678", "medium"),
    ("abcdefg1", "strong"),
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
