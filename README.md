# 🤝 Mentor-Matching Agent

**AI-powered mentor-to-participant matching for professional development programmes.**

Built with [nanoclaw](https://github.com) · Streamlit · Groq (LLaMA 3.3 70B) · Built by YounHee Choi

---

## What it does

This tool helps programme coordinators match participants to the right mentor using AI — in seconds, not hours.

**4-step workflow:**

| Step | What happens |
|------|-------------|
| 1 · Mentors | Register mentors via Excel upload or manual entry |
| 2 · Participants | Add participants (anonymised aliases only) |
| 3 · AI Match | AI analyses each participant's needs and selects the best mentor with a match score and rationale |
| 4 · Schedule | Generates a full weekly mentoring schedule, ready to share |

### AI output per participant
- Primary need & urgency level (High / Medium / Low)
- Best mentor match with % score and reasoning
- Backup mentor recommendation
- First session plan (3 bullet points)
- 4-week goal
- Wellbeing alerts (flags welfare concerns for coordinator review)
- Coordinator note

---

## Demo data included

The app ships with 6 sample mentors (career, tech, wellbeing, finance, leadership, education) and 5 sample participants covering common professional development scenarios — career change, graduate job search, return-to-work, entrepreneurship, and early career.

---

## Quick start

```bash
# 1. Clone / copy this folder
cd generic_coach_match

# 2. Install dependencies
pip install streamlit groq pandas openpyxl python-dotenv

# 3. Create your .env file
cp .env.example .env
# Add your GROQ_API_KEY (free at console.groq.com)

# 4. Run
streamlit run coach_match.py
```

---

## Configuration

```
# .env
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at [console.groq.com](https://console.groq.com).

---

## Privacy & confidentiality

- Participants are entered as aliases only (e.g. "Participant A") — no real names
- No data is stored or transmitted beyond the Groq API call
- Suitable for professional programme coordinators managing sensitive participant data

---

## Tech stack

- **UI:** Streamlit
- **AI:** Groq API — LLaMA 3.3 70B Versatile
- **Data:** pandas + openpyxl (Excel import/export)
- **Framework:** nanoclaw

---

*Built by YounHee Choi — Programme Manager & AI Builder*
