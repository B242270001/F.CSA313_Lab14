"""
AI-ийн бичсэн тестүүд (Claude, claude-opus-5-5, 2026-12-11).
Оролт: validators.py БҮТНЭЭРЭЭ (docstring-спецификаци + код).
Заавар: "код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич".
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
# Спецификаци 1-4 бүгд биелсэн үед True
@pytest.mark.parametrize("email", [
    "user@example.com",
    "a@b.co",
    "first.last@mail.example.mn",
    "user@test.com.mn",          # test.com биш, өөр домэйн
])
def test_valid_emails_accepted(email):
    assert is_valid_email(email) is True


# Дүрэм 1: '@' яг НЭГ
def test_email_without_at_rejected():
    assert is_valid_email("user.example.com") is False


@pytest.mark.parametrize("email", ["a@@b.com", "a@b@c.com"])
def test_email_with_multiple_at_rejected(email):
    assert is_valid_email(email) is False


# Дүрэм 2: '@'-ийн дараа дор хаяж нэг '.'
@pytest.mark.parametrize("email", ["user@localhost", "a@b"])
def test_email_domain_without_dot_rejected(email):
    assert is_valid_email(email) is False


def test_email_dot_only_before_at_rejected():
    # '.' нь зөвхөн @-ийн ӨМНӨ байгаа → дүрэм 2 зөрчинө
    assert is_valid_email("first.last@localhost") is False


def test_email_domain_starting_with_dot_follows_spec_rule_2():
    # "a@.com": СПЕЦИФИКАЦИ ТОДОРХОЙГҮЙ. AI анх False гэж хүлээсэн (домэйны нэр хоосон).
    # Шийдвэр: спецификацийн 2-р дүрмийг ҮГЧЛЭН мөрдөнө — '@'-ийн дараа '.' байгаа тул
    # 1-4 дүрэм бүгд биелнэ → True. Домэйны бүтцийн шалгалт спецификацид байхгүй
    # (README-ийн "Тодруулах асуулт"-д бүртгэв).
    assert is_valid_email("a@.com") is True


# Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
def test_email_empty_local_part_rejected():
    assert is_valid_email("@example.com") is False


# Дүрэм 4: test.com домэйныг хүлээж авахгүй
def test_email_test_domain_rejected():
    assert is_valid_email("a@test.com") is False


def test_email_test_domain_uppercase_rejected():
    # Домэйн нэр том/жижиг үсэг ялгадаггүй → TEST.COM = test.com
    assert is_valid_email("A@TEST.COM") is False


def test_empty_string_rejected():
    assert is_valid_email("") is False


# ------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a1", "abc123", "abcd123"])  # урт 0..7
def test_short_password_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_seven_chars_with_digit_and_letter_is_weak():
    # Зааг: 7 тэмдэгт, тоо ба үсэгтэй ч урт < 8
    assert password_strength("abc1234") == "weak"


@pytest.mark.parametrize("pw", ["abcdefgh", "12345678", "ABCDEFGHIJ", "!!!!!!!!"])
def test_long_password_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcdefg1", "1234567a", "Passw0rd!", "нууцүг12"])
def test_long_password_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"
