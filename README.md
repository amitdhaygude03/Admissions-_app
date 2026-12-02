# 🎓 Stream & Career Predictor

A free Streamlit web app that helps students decide **what to do next** — based on their marks, interests and preferences.

- 🎓 **After 10th** – Science (PCM / PCB), Commerce, Arts / Humanities, Diploma (Polytechnic) or ITI / Vocational
- 🚀 **After 12th** – 30+ courses & careers across **every stream** (Science PCM / PCB / PCMB, Commerce with & without Maths, Arts)

🔗 Original live app: https://admissions-app-amitdhaygude.streamlit.app/#after-10th

---

## ✨ What's new in this version

| Before | Now |
|---|---|
| Only 10th predictor, 3 streams, 1 hard-coded `if/else` | **Two predictors** (10th and 12th) with a proper scoring engine |
| Only marks were used | Marks + **strengths** + **interests** + exam comfort + course length |
| Only one answer | **Ranked list** with fit %, confidence, reasons, exams, duration, careers |
| Plain default look | **Redesigned UI**: illustrated background, hero banners, glass cards, score bars, mobile friendly |
| Single-file code | Clean structure: `app.py` (UI), `engine.py` (logic), `data.py` (knowledge) |

---

## 🧠 How the prediction works

The model is a **transparent weighted scoring system** — you can always see *why* something ranked where it did.

```
Fit % = 75% × (academic match − penalties)  +  25% × interest match
```

1. **Academic match** = 65 % *weighted marks* + 35 % *relative strength*
   - Every path has subject weights (e.g. Engineering: Maths 40 %, Physics 35 % …).
   - Relative strength checks whether your *best* subjects are the ones that path needs, not just your total.
2. **Penalties (reality checks)**
   - Weak marks in must-have subjects (e.g. Maths/Science below 60 for PCM).
   - Not reaching the typical cut-off for competitive courses (MBBS, CA, JEE courses …).
   - Low comfort with tough entrance exams, or wanting a shorter course.
3. **Interest match** – up to 4 interests you pick; each path has interest tags.
4. **Confidence** – based on the gap between the #1 and #2 result (*High / Medium / Close call*).

> ⚠️ **Honest note on accuracy:** this is a rule-based guidance tool, **not** a model trained on real admission data. It cannot know your exact state cut-offs, finances or family situation. Use it as a smart starting point and confirm with teachers, a counsellor and official admission websites.

---

## 📁 Project structure

```
├── app.py                 # Streamlit UI (pages, styling, result cards)
├── engine.py              # Prediction engine (scoring logic)
├── data.py                # Streams, careers, weights, cut-offs, exams
├── images_data.py         # Background & hero images embedded in code (no assets folder needed)
├── requirements.txt       # Python dependencies
├── README.md
└── .streamlit/
    └── config.toml        # Theme colours
```

> ✅ **Upload all `.py` files** (`app.py`, `engine.py`, `data.py`, `images_data.py`) plus `requirements.txt` to the **same folder** of your GitHub repo. The `.streamlit/config.toml` file is optional (theme only).

---

## 🚀 Run locally

```bash
# 1. (optional) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. install
pip install -r requirements.txt

# 3. run
streamlit run app.py
```

Then open http://localhost:8501

## ☁️ Deploy free on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Go to https://share.streamlit.io → **New app**.
3. Select your repo, branch and `app.py` → **Deploy**.

---

## 🛠️ Customise

- **Add / edit a career or stream** → only edit `data.py` (name, subject weights, interest tags, cut-off, exams).
- **Change how strict it is** → edit the constants at the top of `engine.py` (`INTEREST_WEIGHT`, `ABS_SHARE`, `REL_SHARE`).
- **Change colours** → `.streamlit/config.toml` and the CSS block in `app.py`.
- **Use real photos as background** → change the `background-image` URL in `inject_css()` in `app.py` (or replace the entries in `images_data.py`).

---

## 📌 Notes

- `stream_predictor.pkl` from the old version is **no longer needed**. It only held a reference to a function (`predict_stream`), not a trained model, so it was not used by the app.
- Entrance exams, cut-offs and rules change every year — always verify on official websites.

---

## 👤 Author

**Amit Dhaygude** – Data Analyst · AI Specialist · Web Developer, Pune
📧 [amitdhaygude22@gmail.com](mailto:amitdhaygude22@gmail.com) · 🌐 [Portfolio](https://amitdhaygude.netlify.app) · 💻 [GitHub](https://github.com/amitdhaygude03)
