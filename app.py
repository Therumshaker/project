"""
Uchilishte - Streamlit versiya s chatbot.
Startirane:  streamlit run streamlit_app.py
"""

import json
import os
import random
from datetime import datetime

import streamlit as st

DATA_FILE = "school_data.json"
DAYS = ["ponedelnik", "vtornik", "sryada", "chetvartak", "petak"]

st.set_page_config(page_title="Uchilishte", page_icon="🏫", layout="wide")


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
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return default_data()


def save(data):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def average(grades):
    flat = [g for lst in grades.values() for g in lst]
    return sum(flat) / len(flat) if flat else 0.0


# ---------------------------------------------------------------- CHATBOT
def has(text, *words):
    return any(w in text for w in words)


def find_student(data, text):
    for name in data["students"]:
        if name.lower() in text:
            return name
    return None


def find_subject(data, text):
    for s in data["subjects"]:
        if s.lower() in text:
            return s
    return None


def find_day(text):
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


def bot_reply(data, text):
    t = text.lower().strip()
    student = find_student(data, t)
    subject = find_subject(data, t)
    day = find_day(t)

    if has(t, "zdravej", "zdr", "hello", "hi", "hey", "pozdrav"):
        return random.choice(["Zdravej! Kak moga da pomogna?",
                              "Zdravei! Pitai me za ocenki, programa ili uchiteli."])

    if has(t, "pomosht", "help", "kakvo mozhesh", "kakvo umeesh"):
        return ("Moga da otgovarya na vaprosi za:\n\n"
                "- **programa:** `kakvo ima v ponedelnik?` / `programa dnes`\n"
                "- **ocenki:** `ocenkite na Ivan` / `sreden uspeh na Maria`\n"
                "- **uchiteli:** `koj vodi matematika?`\n"
                "- **predmeti:** `koi predmeti imame?`\n"
                "- **klasirane:** `koj e nai-dobar?`\n"
                "- **ucheniczi:** `koi sa uchenicite?`")

    if has(t, "dnes", "today") and not day:
        idx = datetime.now().weekday()
        if idx >= 5:
            return "Dnes e pochiven den - nyama uroci!"
        day = DAYS[idx]

    if has(t, "programa", "uroci", "ima v", "schedule", "kakvo ima") or (day and not student):
        if day:
            return f"Programa za **{day}**: " + ", ".join(data["schedule"][day])
        return "Za koi den? (ponedelnik - petak)"

    if has(t, "uchitel", "koj vodi", "prepodavatel", "teacher"):
        if subject:
            return f"**{subject}** se vodi ot {data['teachers'].get(subject, 'neizvesten')}."
        return "Uchiteli:\n\n" + "\n".join(f"- {s}: {u}" for s, u in data["teachers"].items())

    if has(t, "predmet", "subjects"):
        return "Predmeti: " + ", ".join(data["subjects"])

    if has(t, "nai-dobar", "nai dobar", "otlichnik", "best", "top"):
        if not data["students"]:
            return "Oshte nyama ucheniczi."
        best = max(data["students"], key=lambda n: average(data["students"][n]["grades"]))
        return f"Nai-visok uspeh ima **{best}**: {average(data['students'][best]['grades']):.2f}"

    if student and has(t, "uspeh", "sreden", "average"):
        return f"Sredniyat uspeh na **{student}** e {average(data['students'][student]['grades']):.2f}"

    if student and has(t, "ocenk", "grades", "belezhk"):
        g = data["students"][student]["grades"]
        if not g:
            return f"{student} oshte nyama ocenki."
        if subject:
            return f"{student} po {subject}: {g.get(subject, 'nyama ocenki')}"
        return f"Ocenkite na **{student}**:\n\n" + "\n".join(f"- {s}: {v}" for s, v in g.items())

    if student:
        info = data["students"][student]
        return f"**{student}** e ot klas {info['class']} i ima uspeh {average(info['grades']):.2f}."

    if has(t, "ucheni", "students", "klas"):
        if not data["students"]:
            return "Oshte nyama ucheniczi."
        return "Ucheniczi: " + ", ".join(f"{n} ({i['class']})" for n, i in data["students"].items())

    if has(t, "chao", "nasreshta", "bye"):
        return "Chao! Uspeh v uchilishte! 👋"

    return random.choice(["Ne razbrah. Napishi 'pomosht' za primeri.",
                          "Hmm, ne sam siguren. Opitai s drugi dumi ili napishi 'pomosht'."])


# ---------------------------------------------------------------- SUSTOYANIE
if "data" not in st.session_state:
    st.session_state.data = load()
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Zdravej! Az sum uchilishtniyat asistent. Napishi `pomosht`, za da vidish kakvo moga."}
    ]

data = st.session_state.data

# ---------------------------------------------------------------- UI
st.title("🏫 Uchilishte")
tab_chat, tab_students, tab_grades, tab_schedule = st.tabs(
    ["💬 Chatbot", "👨‍🎓 Ucheniczi", "📝 Ocenki", "📅 Programa"]
)

# --- Chatbot
with tab_chat:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Napishi vapros..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.messages.append({"role": "assistant", "content": bot_reply(data, prompt)})
        st.rerun()

    if st.button("Izchisti chata"):
        st.session_state.messages = st.session_state.messages[:1]
        st.rerun()

# --- Ucheniczi
with tab_students:
    st.subheader("Spisak")
    rows = [
        {"Ime": n, "Klas": i["class"], "Sreden uspeh": round(average(i["grades"]), 2)}
        for n, i in data["students"].items()
    ]
    st.dataframe(rows, use_container_width=True)

    st.subheader("Dobavi uchenik")
    with st.form("add_student", clear_on_submit=True):
        name = st.text_input("Ime")
        klas = st.text_input("Klas", value="8A")
        if st.form_submit_button("Dobavi"):
            name = name.strip()
            if not name:
                st.error("Vavedi ime.")
            elif name in data["students"]:
                st.error("Takav uchenik veche ima.")
            else:
                data["students"][name] = {"class": klas.strip() or "?", "grades": {}}
                save(data)
                st.success(f"{name} e dobaven.")
                st.rerun()

# --- Ocenki
with tab_grades:
    if not data["students"]:
        st.info("Pyrvo dobavi uchenik.")
    else:
        with st.form("add_grade", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            student = c1.selectbox("Uchenik", list(data["students"]))
            subject = c2.selectbox("Predmet", data["subjects"])
            grade = c3.number_input("Ocenka", min_value=2, max_value=6, value=6, step=1)
            if st.form_submit_button("Zapishi ocenka"):
                data["students"][student]["grades"].setdefault(subject, []).append(int(grade))
                save(data)
                st.success("Ocenkata e zapisana.")
                st.rerun()

        st.subheader("Vsichki ocenki")
        for n, i in data["students"].items():
            with st.expander(f"{n} (klas {i['class']}) - uspeh {average(i['grades']):.2f}"):
                if i["grades"]:
                    for s, v in i["grades"].items():
                        st.write(f"**{s}:** {', '.join(map(str, v))}")
                else:
                    st.write("Oshte nyama ocenki.")

# --- Programa
with tab_schedule:
    cols = st.columns(5)
    for col, d in zip(cols, DAYS):
        with col:
            st.markdown(f"**{d.capitalize()}**")
            for n, subj in enumerate(data["schedule"][d], 1):
                st.write(f"{n}. {subj}")
    st.subheader("Uchiteli")
    st.dataframe(
        [{"Predmet": s, "Uchitel": u} for s, u in data["teachers"].items()],
        use_container_width=True,
    )
