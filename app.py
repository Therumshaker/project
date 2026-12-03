#!/usr/bin/env python3
"""
Uchilishte - prosta shkolna sistema s vgraden chatbot.
Bez nuzhda ot instalirane na nishto (samo Python 3.8+).
Danni se pazyat v school_data.json
"""

import json
import os
import random
from datetime import datetime

DATA_FILE = "school_data.json"
DAYS = ["ponedelnik", "vtornik", "sryada", "chetvartak", "petak"]


# ---------------------------------------------------------------- DANNI
def default_data():
    return {
        "subjects": ["Matematika", "Balgarski ezik", "Anglijski ezik", "Informatika", "Istoriya"],
        "teachers": {
            "Matematika": "g-n Ivanov",
            "Balgarski ezik": "g-zha Petrova",
            "Anglijski ezik": "g-zha Georgieva",
            "Informatika": "g-n Dimitrov",
            "Istoriya": "g-n Stoyanov",
        },
        "schedule": {
            "ponedelnik": ["Matematika", "Balgarski ezik", "Informatika"],
            "vtornik": ["Anglijski ezik", "Istoriya", "Matematika"],
            "sryada": ["Informatika", "Balgarski ezik", "Anglijski ezik"],
            "chetvartak": ["Istoriya", "Matematika", "Informatika"],
            "petak": ["Balgarski ezik", "Anglijski ezik", "Istoriya"],
        },
        "students": {
            "Ivan": {"class": "8A", "grades": {"Matematika": [6, 5], "Informatika": [6]}},
            "Maria": {"class": "8A", "grades": {"Anglijski ezik": [6, 6], "Istoriya": [5]}},
        },
    }


def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return default_data()


def save(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- POMOSHTNI
def average(grades):
    flat = [g for lst in grades.values() for g in lst]
    return sum(flat) / len(flat) if flat else 0.0


def find_student(data, text):
    text = text.lower()
    for name in data["students"]:
        if name.lower() in text:
            return name
    return None


def find_subject(data, text):
    text = text.lower()
    for s in data["subjects"]:
        if s.lower() in text:
            return s
    return None


def find_day(text):
    text = text.lower()
    aliases = {
        "ponedelnik": ["ponedelnik", "monday"],
        "vtornik": ["vtornik", "tuesday"],
        "sryada": ["sryada", "wednesday"],
        "chetvartak": ["chetvartak", "thursday"],
        "petak": ["petak", "friday"],
    }
    for day, words in aliases.items():
        if any(w in text for w in words):
            return day
    return None


def today_key():
    idx = datetime.now().weekday()
    return DAYS[idx] if idx < 5 else None


# ---------------------------------------------------------------- CHATBOT
def has(text, *words):
    return any(w in text for w in words)


def bot_reply(data, text):
    t = text.lower().strip()
    student = find_student(data, t)
    subject = find_subject(data, t)
    day = find_day(t)

    if has(t, "zdravej", "zdr", "hello", "hi", "hey", "pozdrav"):
        return random.choice(["Zdravej! Kak moga da pomogna?",
                              "Zdravei! Pitai me za ocenki, programa ili uchiteli."])

    if has(t, "pomosht", "help", "kakvo mozhesh", "kakvo umeesh"):
        return ("Moga da otgovarya na vaprosi za:\n"
                "  - programa:  'kakvo ima v ponedelnik?' / 'programa dnes'\n"
                "  - ocenki:    'ocenkite na Ivan' / 'sreden uspeh na Maria'\n"
                "  - uchiteli:  'koj vodi matematika?'\n"
                "  - predmeti:  'koi predmeti imame?'\n"
                "  - klasiraneto: 'koj e nai-dobar?'\n"
                "  - ucheniczi: 'koi sa uchenicite?'")

    if has(t, "dnes", "today") and not day:
        d = today_key()
        if not d:
            return "Dnes e pochiven den - nyama uroci!"
        day = d

    if has(t, "programa", "uroci", "ima v", "schedule", "kakvo ima") or (day and not student):
        if day:
            return f"Programa za {day}: " + ", ".join(data["schedule"][day])
        return "Za koi den? (ponedelnik - petak)"

    if has(t, "uchitel", "koj vodi", "prepodavatel", "teacher"):
        if subject:
            return f"{subject} se vodi ot {data['teachers'].get(subject, 'neizvesten')}."
        return "Uchiteli: " + "; ".join(f"{s} - {u}" for s, u in data["teachers"].items())

    if has(t, "predmet", "subjects"):
        return "Predmeti: " + ", ".join(data["subjects"])

    if has(t, "nai-dobar", "nai dobar", "otlichnik", "best", "top"):
        if not data["students"]:
            return "Oshte nyama ucheniczi."
        best = max(data["students"], key=lambda n: average(data["students"][n]["grades"]))
        return f"Nai-visok uspeh ima {best}: {average(data['students'][best]['grades']):.2f}"

    if student and has(t, "uspeh", "sreden", "average"):
        return f"Sredniyat uspeh na {student} e {average(data['students'][student]['grades']):.2f}"

    if student and has(t, "ocenk", "grades", "belezhk", "bel"):
        g = data["students"][student]["grades"]
        if not g:
            return f"{student} oshte nyama ocenki."
        if subject:
            return f"{student} po {subject}: {g.get(subject, 'nyama ocenki')}"
        return f"Ocenkite na {student}:\n" + "\n".join(f"  {s}: {v}" for s, v in g.items())

    if student:
        info = data["students"][student]
        return f"{student} e ot klas {info['class']} i ima uspeh {average(info['grades']):.2f}."

    if has(t, "ucheni", "students", "klas"):
        if not data["students"]:
            return "Oshte nyama ucheniczi."
        return "Ucheniczi: " + ", ".join(f"{n} ({i['class']})" for n, i in data["students"].items())

    if has(t, "chao", "nasreshta", "bye", "exit", "izhod"):
        return "BYE"

    return random.choice(["Ne razbrah. Napishi 'pomosht' za primeri.",
                          "Hmm, ne sam siguren. Opitai pak s drugi dumi ili napishi 'pomosht'."])


def chatbot(data):
    print("\n=== Uchilishten chatbot === (napishi 'chao' za izhod, 'pomosht' za pomosht)")
    while True:
        text = input("Ti: ").strip()
        if not text:
            continue
        reply = bot_reply(data, text)
        if reply == "BYE":
            print("Bot: Chao! Uspeh v uchilishte!")
            break
        print("Bot:", reply)


# ---------------------------------------------------------------- MENYU
def add_student(data):
    name = input("Ime na uchenika: ").strip()
    if not name or name in data["students"]:
        print("Nevalidno ili veche syshtestvuva.")
        return
    klas = input("Klas (napr. 8A): ").strip() or "?"
    data["students"][name] = {"class": klas, "grades": {}}
    save(data)
    print("Dobaven.")


def add_grade(data):
    name = input("Ime na uchenika: ").strip()
    if name not in data["students"]:
        print("Nyama takyv uchenik.")
        return
    print("Predmeti:", ", ".join(data["subjects"]))
    subj = input("Predmet: ").strip()
    if subj not in data["subjects"]:
        print("Nyama takyv predmet.")
        return
    try:
        grade = int(input("Ocenka (2-6): "))
        if not 2 <= grade <= 6:
            raise ValueError
    except ValueError:
        print("Ocenkata trqbva da e ot 2 do 6.")
        return
    data["students"][name]["grades"].setdefault(subj, []).append(grade)
    save(data)
    print("Ocenkata e zapisana.")


def list_students(data):
    print("\n--- Ucheniczi ---")
    for n, i in data["students"].items():
        print(f"{n:15} klas {i['class']:4} uspeh {average(i['grades']):.2f}")


def show_schedule(data):
    print("\n--- Programa ---")
    for d in DAYS:
        print(f"{d:12}: " + ", ".join(data["schedule"][d]))


def main():
    data = load()
    actions = {
        "1": ("Dobavi uchenik", add_student),
        "2": ("Dobavi ocenka", add_grade),
        "3": ("Spisak ucheniczi", list_students),
        "4": ("Programa", show_schedule),
        "5": ("Chatbot", chatbot),
    }
    while True:
        print("\n===== UCHILISHTE =====")
        for k, (label, _) in actions.items():
            print(f"{k}. {label}")
        print("0. Izhod")
        choice = input("Izbor: ").strip()
        if choice == "0":
            save(data)
            print("Dovizhdane!")
            break
        if choice in actions:
            actions[choice][1](data)
        else:
            print("Nevaliden izbor.")


if __name__ == "__main__":
    main()
