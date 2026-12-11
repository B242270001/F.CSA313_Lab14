
import csv
import re
import sys

path = sys.argv[1]
errors = 0

with open(path, encoding="utf-8", newline="") as f:
    rows = list(enumerate(csv.DictReader(f), start=2))

print("Мөрийн тоо:", len(rows))

if len(rows) != 20:
    print("Мөрийн тоо буруу байна")
    errors += 1

emails = {}

for num, row in rows:
    for col in ["name", "email", "age", "country", "role"]:
        if row[col].strip() == "":
            print(f"Мөр {num}: {col} хоосон")
            errors += 1

    email = row["email"].strip()

    if email != "" and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        print(f"Мөр {num}: email буруу")
        errors += 1

    try:
        age = int(row["age"])
        if age <= 0 or age >= 120:
            print(f"Мөр {num}: age буруу")
            errors += 1
    except ValueError:
        print(f"Мөр {num}: age тоо биш")
        errors += 1

    if email != "":
        if email not in emails:
            emails[email] = []
        emails[email].append(num)

for email in emails:
    if len(emails[email]) > 1:
        print(f"Мөр {', '.join(map(str, emails[email]))}: {email} давхардсан")
        errors += 1

print("Нийт асуудал:", errors)

if errors == 0:
    print("Асуудал олдсонгүй")
