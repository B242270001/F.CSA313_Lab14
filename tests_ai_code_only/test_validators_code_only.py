import pytest

from validators import is_valid_email, password_strength


# ---------- is_valid_email ----------

@pytest.mark.parametrize("email", [
    "user@example.com",
    "first.last@must.edu.mn",
    "user+tag@gmail.com",
])
def test_valid_email_returns_true(email):
    assert is_valid_email(email) is True


@pytest.mark.parametrize("email", [
    "",
    "userexample.com",
    "test.com",
])
def test_email_without_at_returns_false(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "user@test.com",
    "@test.com",
])
def test_blocked_domain_returns_false(email):
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", [
    "user@test.com.mn",      # "@test.com"-оор төгсөөгүй
    "user@mytest.com",       # өөр домэйн
    "user@mail.test.com",    # дэд домэйн
    "user@test.co",          # нэг тэмдэгтээр дутуу
])
def test_domain_similar_to_blocked_returns_true(email):
    assert is_valid_email(email) is True


# Одоогийн хэрэгжүүлэлтийн сул талыг баримтжуулсан тестүүд:
# шаардлага биш, шалгалтыг чангатгавал эдгээрийг өөрчилнө.
@pytest.mark.parametrize("email", [
    "@",
    "user@",
    "@example.com",
    "a@@b.com",
    "user@TEST.COM",         # том, жижиг үсэг ялгадаг
])
def test_current_behavior_accepts_malformed_email(email):
    assert is_valid_email(email) is True


# ---------- password_strength ----------

@pytest.mark.parametrize("pw", [
    "",
    "a",
    "abc123",
    "abcdefg",
    "1234567",
    "abcd123",               # 7 тэмдэгт: үсэг, тоотой ч богино
])
def test_short_password_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", [
    "abcdefgh",              # зөвхөн үсэг
    "12345678",              # зөвхөн тоо
    "!@#$%^&*",              # зөвхөн тусгай тэмдэгт
    "        ",              # 8 хоосон зай
    "abcdefg!",              # үсэг + тусгай тэмдэгт, тоогүй
    "1234567!",              # тоо + тусгай тэмдэгт, үсэггүй
])
def test_long_password_missing_letter_or_digit_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", [
    "abcdefg1",              # яг 8 тэмдэгт, 1 тоо
    "1234567a",              # яг 8 тэмдэгт, 1 үсэг
    "Passw0rd!",
    "нууцүг123",             # кирилл үсэг
    "a1" * 50,               # урт нууц үг
])
def test_long_password_with_letter_and_digit_is_strong(pw):
    assert password_strength(pw) == "strong"


@pytest.mark.parametrize("pw, expected", [
    ("abcde12", "weak"),     # 7
    ("abcdef12", "strong"),  # 8
    ("abcdefg12", "strong"), # 9
])
def test_length_boundary(pw, expected):
    assert password_strength(pw) == expected
