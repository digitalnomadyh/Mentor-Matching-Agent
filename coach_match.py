"""
Mentor-Matching Agent  |  nanoclaw  |  Built by YounHee Choi
Step 1: Mentors (manual or Excel) | Step 2: Participants (manual or Excel)
Step 3: AI Match | Step 4: Weekly Schedule
"""

import streamlit as st
import json
import io
import pandas as pd
from datetime import datetime
from core import get_groq, ask_groq, parse_json, load_config, render_footer

cfg = load_config()
GROQ_API_KEY = cfg["groq_api_key"]

st.set_page_config(page_title="Mentor Matching Agent", page_icon="🤝", layout="wide")

st.markdown("""
<style>
    .stApp{background-color:#f5f7fa}
    [data-testid="stSidebar"]{background-color:#1b3a2d}
    [data-testid="stSidebar"] *{color:white!important}
    .hero{background:linear-gradient(135deg,#1b3a2d,#2e7d52 60%,#4aad7a);color:white;padding:24px 28px;border-radius:14px;margin-bottom:20px}
    .hero h1{font-size:1.7rem;font-weight:800;margin:0 0 4px 0}
    .hero p{font-size:.9rem;opacity:.8;margin:0}
    .step-header{background:white;border-radius:12px;padding:16px 20px;margin-bottom:16px;box-shadow:0 2px 8px rgba(0,0,0,.06);border-left:5px solid #2e7d52}
    .stat-card{background:white;border-radius:12px;padding:18px 14px;text-align:center;box-shadow:0 2px 10px rgba(0,0,0,.06)}
    .stat-num{font-size:2.2rem;font-weight:900}
    .stat-label{font-size:.8rem;color:#666;margin-top:4px}
    .record-card{background:white;border-radius:12px;padding:16px 18px;margin:8px 0;box-shadow:0 2px 8px rgba(0,0,0,.05);border-left:5px solid #4aad7a}
    .match-card{background:linear-gradient(135deg,#f0fff6,#f8f0ff);border-radius:12px;padding:18px 20px;margin:10px 0;box-shadow:0 2px 10px rgba(0,0,0,.07);border:2px solid #2e7d52}
    .tag{display:inline-block;padding:2px 10px;border-radius:12px;font-size:11px;font-weight:600;margin:2px}
    .tag-green{background:#e6f4ea;color:#1a7c34}
    .tag-pink{background:#fce4ec;color:#880e4f}
    .schedule-block{background:#1b3a2d;color:#e0e0e0;border-radius:12px;padding:20px;font-family:'Courier New',monospace;font-size:.86rem;line-height:1.8;white-space:pre-wrap}
    .notice{background:#fff8e1;border-left:4px solid #f9a825;border-radius:8px;padding:10px 14px;font-size:.83rem;color:#555}
    .alert{background:#fce8e6;border-left:4px solid #ea4335;border-radius:8px;padding:10px 14px;font-size:.83rem;color:#c0392b}
</style>
""", unsafe_allow_html=True)

DEMO_MENTORS = [
    {"name":"Sarah Mitchell","role":"Career Development & Job Search Coach","expertise":"Resume Writing, Interview Coaching, LinkedIn Optimisation, Career Pivoting, Salary Negotiation","background":"Former Head of Talent at a FTSE 100 firm. 18 years recruiting across tech, finance, and consulting sectors.","availability":"Mon/Wed/Fri — 2 sessions/week","languages":"English, French","note":"Strong industry network; can facilitate introductions"},
    {"name":"James Tan","role":"Tech Industry & Skills Mentor","expertise":"Software Engineering, Cloud Platforms, Agile/Scrum, Coding Bootcamp Support, IT Career Pathways","background":"Senior Software Engineer at a global tech company. Volunteers with career transition programmes.","availability":"Tue/Thu — 2 sessions/week","languages":"English, Mandarin","note":"Ideal for participants moving into tech or upskilling"},
    {"name":"Dr. Priya Sharma","role":"Wellbeing & Confidence Coach","expertise":"Stress Management, Imposter Syndrome, Work-Life Balance, Anxiety, Building Resilience, Mindfulness","background":"Organisational psychologist. 12 years coaching professionals through career transitions and burnout recovery.","availability":"Mon/Tue/Thu — 3 sessions/week","languages":"English, Hindi","note":"Refers to professional services when clinical support is needed"},
    {"name":"Linda Okafor","role":"Finance & Business Startup Mentor","expertise":"Budgeting, Business Planning, Startup Finance, Freelancing, Grant Applications, Financial Independence","background":"CFP and former SME advisor. Runs workshops on financial literacy for early-career professionals.","availability":"Wed/Fri — 2 sessions/week","languages":"English","note":"Great for participants exploring self-employment or side ventures"},
    {"name":"Tom Eriksson","role":"Leadership & Professional Skills Mentor","expertise":"Stakeholder Management, Executive Presence, Public Speaking, Cross-cultural Communication, Management","background":"Ex-COO at a multinational. Now an executive coach working with mid-career and senior professionals.","availability":"Mon/Wed — 2 sessions/week","languages":"English, Swedish, German","note":"Particularly effective with participants targeting senior roles"},
    {"name":"Mei-Lin Huang","role":"Education & Early Career Mentor","expertise":"University Applications, Graduate Job Market, Internships, Study Skills, Digital Literacy, Networking","background":"University careers advisor turned independent coach. 10 years supporting students and graduates.","availability":"Mon/Wed/Fri — 2 sessions/week","languages":"English, Mandarin, Cantonese","note":"Excellent with early-career participants and recent graduates"},
]

DEMO_PARTICIPANTS = [
    {"alias":"Participant A","gender":"Female","age_group":"30s","arrival":"3 months","programme_week":4,"profile":"Recently made redundant after 8 years in marketing. Wants to pivot into UX/product management. Has transferable skills in user research and project coordination but lacks formal tech credentials. Reports low confidence following redundancy. Has not updated CV in years."},
    {"alias":"Participant B","gender":"Male","age_group":"20s","arrival":"6 months","programme_week":8,"profile":"Recent computer science graduate. Applied to 12 graduate roles without success. Strong technical skills but struggles with interviews and professional networking. Financial pressure — student loan payments begin next month. Isolated and losing motivation."},
    {"alias":"Participant C","gender":"Female","age_group":"40s","arrival":"1 month","programme_week":2,"profile":"Returning to work after a 7-year career break (family caregiving). Significant anxiety around re-entering the workforce. Unsure how to present the gap on her CV. Previously a senior accountant. Wants to ease back in with flexible or part-time roles first."},
    {"alias":"Participant D","gender":"Male","age_group":"50s","arrival":"12 months","programme_week":12,"profile":"Experienced operations manager passed over for promotion twice. Wants to move to a different organisation or start a consultancy. Stable, motivated, and financially secure. Needs guidance on personal positioning and business planning."},
    {"alias":"Participant E","gender":"Female","age_group":"Teens","arrival":"8 months","programme_week":6,"profile":"18-year-old, first-generation university applicant. Wants to study medicine but unsure about application strategy, personal statements, and interviews. No professional network. Lacks a mentor figure. High academic potential but limited career exposure."},
]

def init_state():
    for k, v in [("mentors",[]),("participants",[]),("matches",{}),("schedule",""),("editing_mentor",None),("editing_participant",None)]:
        if k not in st.session_state:
            st.session_state[k] = v

def to_str(val, sep="<br>"):
    if val is None: return ""
    if isinstance(val, list): return sep.join(str(v) for v in val)
    return str(val)

def _clean(val):
    s = str(val).strip()
    return "" if s.lower() == "nan" else s

def _make_excel(data, columns, sheet):
    df = pd.DataFrame([data], columns=columns)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        df.to_excel(w, index=False, sheet_name=sheet)
    return buf.getvalue()

def make_mentor_template():
    return _make_excel(
        {"Name":"Sarah Mitchell","Role":"Career Development Coach","Expertise":"Resume Writing, Interview Coaching, LinkedIn","Background":"18 years in talent and recruitment","Availability":"Mon/Wed — 2 sessions/week","Languages":"English, French","Coordinator Note":"Strong network; can facilitate introductions"},
        ["Name","Role","Expertise","Background","Availability","Languages","Coordinator Note"], "Mentors")

def make_participant_template():
    return _make_excel(
        {"Alias":"Participant A","Gender":"Female","Age Group":"30s","Arrival":"3 months","Programme Week":4,"Profile":"Describe situation, needs, goals. Use aliases only — no real names."},
        ["Alias","Gender","Age Group","Arrival","Programme Week","Profile"], "Participants")

def excel_to_mentors(file):
    try:
        df = pd.read_excel(file, sheet_name=0)
        df.columns = [c.strip() for c in df.columns]
        missing = {"Name","Role","Expertise"} - set(df.columns)
        if missing: return [], f"Missing columns: {', '.join(missing)}"
        mentors, skipped = [], 0
        for _, row in df.iterrows():
            name, role, exp = _clean(row.get("Name","")), _clean(row.get("Role","")), _clean(row.get("Expertise",""))
            if not name or not role or not exp: skipped += 1; continue
            mentors.append({"name":name,"role":role,"expertise":exp,"background":_clean(row.get("Background","")),"availability":_clean(row.get("Availability","")),"languages":_clean(row.get("Languages","")),"note":_clean(row.get("Coordinator Note",""))})
        msg = f"Imported {len(mentors)} mentor(s)."
        if skipped: msg += f" Skipped {skipped} incomplete row(s)."
        return mentors, msg
    except Exception as e:
        return [], f"Error: {e}"

def excel_to_participants(file):
    gender_opts = ["Female","Male","Prefer not to say","Other"]
    age_opts = ["Teens","20s","30s","40s","50s","60s+"]
    try:
        df = pd.read_excel(file, sheet_name=0)
        df.columns = [c.strip() for c in df.columns]
        missing = {"Alias","Profile"} - set(df.columns)
        if missing: return [], f"Missing columns: {', '.join(missing)}"
        participants, skipped = [], 0
        for _, row in df.iterrows():
            alias, profile = _clean(row.get("Alias","")), _clean(row.get("Profile",""))
            if not alias or not profile: skipped += 1; continue
            gender = _clean(row.get("Gender",""))
            if gender not in gender_opts: gender = "Prefer not to say"
            age = _clean(row.get("Age Group",""))
            if age not in age_opts: age = "20s"
            try: week = int(row.get("Programme Week",1))
            except: week = 1
            participants.append({"alias":alias,"gender":gender,"age_group":age,"arrival":_clean(row.get("Arrival","")),"programme_week":week,"profile":profile})
        msg = f"Imported {len(participants)} participant(s)."
        if skipped: msg += f" Skipped {skipped} incomplete row(s)."
        return participants, msg
    except Exception as e:
        return [], f"Error: {e}"

def analyse_and_match(client, participant, mentors):
    mentor_list = "\n".join([f"Mentor {i+1}: {m['name']} | {m['role']} | Expertise: {m['expertise']} | Note: {m.get('note','')}" for i, m in enumerate(mentors)])
    prompt = f"""You are a professional mentoring programme coordinator. Analyse this participant and match them to the best mentor.
Participant: {participant['alias']} | Age: {participant['age_group']} | Gender: {participant['gender']}
Time in programme: {participant['arrival']} | Week: {participant['programme_week']}
Profile: {participant['profile']}
Available Mentors:\n{mentor_list}
Respond ONLY in this JSON format:
{{"primary_need":"Most urgent need in one sentence","need_categories":["Career Change","Job Search","Skills Development","Confidence & Wellbeing","Leadership","Finance & Business","Education & Early Career","Interview Prep","Networking","Work-Life Balance"],"urgency":"high or medium or low","safeguarding_note":"Any welfare concern, or null","mentoring_hours_per_week":1,"best_match_index":0,"match_score":90,"match_reason":"2-3 sentences","second_match_index":1,"session_plan":"3 bullet points for first session","four_week_goal":"What to achieve in 4 weeks","coordinator_note":"One line for ops team"}}"""
    return parse_json(ask_groq(client, prompt), fallback={"primary_need":"Needs assessment required","need_categories":[],"urgency":"medium","safeguarding_note":None,"mentoring_hours_per_week":1,"best_match_index":0,"match_score":70,"match_reason":"General fit.","second_match_index":1,"session_plan":"Introductions / Needs assessment / Goal setting","four_week_goal":"Build trust and establish a clear action plan","coordinator_note":"Manual review recommended"})

def generate_schedule(client, participants, matches, mentors):
    lines = []
    for i, p in enumerate(participants):
        r = matches.get(i, {})
        midx = r.get("best_match_index", 0)
        mname = mentors[midx]["name"] if midx < len(mentors) else "TBD"
        sf = " WELLBEING ALERT" if r.get("safeguarding_note") else ""
        lines.append(f"- {p['alias']} ({p['age_group']}) | {r.get('urgency','?').upper()} | Mentor: {mname} | {r.get('mentoring_hours_per_week',1)}h/wk | {to_str(r.get('primary_need',''),sep=' / ')[:60]}{sf}")
    week = participants[0].get("programme_week","?") if participants else "?"
    prompt = f"""You are a professional mentoring programme coordinator. Generate a professional Weekly Mentoring Schedule for Week {week}.
Assignments:\n{chr(10).join(lines)}
Sections: 1. WEEK OVERVIEW  2. WELLBEING & PRIORITY ALERTS  3. PRIORITY SESSIONS  4. FULL WEEKLY SCHEDULE (Mon-Fri)  5. MENTOR WORKLOAD  6. COORDINATOR ACTIONS
Tone: professional, supportive, actionable."""
    return ask_groq(client, prompt, temperature=0.3)

def _upload_excel_ui(label, make_template_fn, parse_fn, template_filename, state_key, rerun_key):
    with st.expander(f"📂 Upload {label} from Excel"):
        if state_key == "mentors":
            st.markdown("**Required:** `Name`, `Role`, `Expertise` &nbsp;|&nbsp; **Optional:** `Background`, `Availability`, `Languages`, `Coordinator Note`")
        else:
            st.markdown("**Required:** `Alias`, `Profile` &nbsp;|&nbsp; **Optional:** `Gender`, `Age Group`, `Arrival`, `Programme Week`")
            st.markdown("<span style='color:#c0392b;font-size:.82rem'>⚠️ Use aliases only — never enter real names.</span>", unsafe_allow_html=True)
        col_dl, col_up = st.columns([1,2])
        with col_dl:
            st.download_button("⬇️ Download Template", data=make_template_fn(), file_name=template_filename,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
        with col_up:
            uploaded = st.file_uploader("Upload filled Excel", type=["xlsx","xls"], key=rerun_key+"_upload", label_visibility="collapsed")
        if uploaded:
            mode = st.radio("Import mode", ["Append to existing","Replace all"], horizontal=True, key=rerun_key+"_mode")
            if st.button(f"✅ Import {label}", type="primary", key=rerun_key+"_btn"):
                new_items, msg = parse_fn(uploaded)
                if new_items:
                    if mode == "Replace all":
                        st.session_state[state_key] = new_items
                    else:
                        st.session_state[state_key].extend(new_items)
                    st.session_state.matches = {}
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

def main():
    init_state()
    with st.sidebar:
        st.markdown("## 🤝 Mentor Match")
        st.markdown("*nanoclaw · AI Mentoring Platform*")
        st.divider()
        st.markdown(f"👥 **Mentors:** {len(st.session_state.mentors)}")
        st.markdown(f"👤 **Participants:** {len(st.session_state.participants)}")
        st.markdown(f"🤖 **Matches:** {len(st.session_state.matches)}")
        st.divider()
        st.markdown("### Quick Start")
        if st.button("📋 Load Demo Data", use_container_width=True):
            st.session_state.mentors = DEMO_MENTORS.copy()
            st.session_state.participants = DEMO_PARTICIPANTS.copy()
            st.session_state.matches = {}
            st.session_state.schedule = ""
            st.rerun()
        if st.button("🗑 Clear All", use_container_width=True):
            st.session_state.mentors = []
            st.session_state.participants = []
            st.session_state.matches = {}
            st.session_state.schedule = ""
            st.rerun()
        st.divider()
        st.caption(f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        st.caption("nanoclaw · Mentor Match")

    st.markdown('<div class="hero"><h1>🤝 Mentor-Matching Agent</h1><p>Professional Mentoring Programme &nbsp;·&nbsp; AI-Powered Coach Matching</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="notice">⚠️ <strong>Confidentiality:</strong> Use aliases only (e.g. Participant A). Never enter real names. This tool is for programme coordinators only.</div>', unsafe_allow_html=True)
    st.write("")

    if not GROQ_API_KEY:
        st.error("GROQ_API_KEY not found in .env")
        return

    client = get_groq()
    tab1, tab2, tab3, tab4 = st.tabs(["👥 Step 1: Mentors","👤 Step 2: Participants","🤖 Step 3: Match","📅 Step 4: Schedule"])

    # TAB 1 ───────────────────────────────────────────────────────────────────
    with tab1:
        st.markdown('<div class="step-header"><strong>👥 Step 1 — Register Mentors</strong><br><span style="color:#666;font-size:.85rem">Upload an Excel file or add manually below.</span></div>', unsafe_allow_html=True)
        _upload_excel_ui("Mentors", make_mentor_template, excel_to_mentors, "Mentor_Template.xlsx", "mentors", "mentor")

        with st.expander("➕ Add New Mentor Manually", expanded=len(st.session_state.mentors)==0):
            with st.form("mentor_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                with c1:
                    m_name  = st.text_input("Full Name *", placeholder="e.g. Sarah Mitchell")
                    m_role  = st.text_input("Role / Title *", placeholder="e.g. Career Development Coach")
                    m_langs = st.text_input("Languages spoken", placeholder="e.g. English, French")
                with c2:
                    m_avail = st.text_input("Availability", placeholder="e.g. Mon/Wed — 2 sessions/week")
                    m_note  = st.text_input("Coordinator note", placeholder="e.g. Best for career changers")
                m_expertise  = st.text_area("Areas of expertise *", placeholder="e.g. Resume Writing, Interview Coaching, LinkedIn", height=80)
                m_background = st.text_area("Professional background", placeholder="Brief bio", height=80)
                if st.form_submit_button("Add Mentor", type="primary", use_container_width=True):
                    if m_name and m_role and m_expertise:
                        st.session_state.mentors.append({"name":m_name,"role":m_role,"expertise":m_expertise,"background":m_background,"availability":m_avail,"languages":m_langs,"note":m_note})
                        st.rerun()
                    else:
                        st.warning("Please fill in Name, Role, and Expertise.")

        st.divider()
        st.subheader(f"Registered Mentors ({len(st.session_state.mentors)})")
        if not st.session_state.mentors:
            st.info("No mentors yet. Upload Excel above, add manually, or use Load Demo Data.")
        for i, m in enumerate(st.session_state.mentors):
            tags = "".join([f'<span class="tag tag-green">{e.strip()}</span>' for e in m["expertise"].split(",")[:4]])
            card = f'<div class="record-card"><div style="font-weight:800;font-size:.95rem;margin-bottom:4px">👤 {m["name"]} <span style="font-weight:400;color:#555;font-size:.83rem">{m["role"]}</span></div>'
            if m.get("background"): card += f'<div style="color:#555;font-size:.82rem;margin-bottom:6px">{m["background"]}</div>'
            card += f'<div style="margin-bottom:4px">{tags}</div>'
            info = []
            if m.get("availability"): info.append(f"🗓 {m['availability']}")
            if m.get("languages"): info.append(f"🗣 {m['languages']}")
            if info: card += f'<div style="color:#777;font-size:.79rem">{" &nbsp;|&nbsp; ".join(info)}</div>'
            if m.get("note"): card += f'<div style="color:#999;font-size:.77rem;font-style:italic;margin-top:3px">{m["note"]}</div>'
            card += '</div>'
            cc, ce, cd = st.columns([5,1,1])
            with cc: st.markdown(card, unsafe_allow_html=True)
            with ce:
                st.write("")
                if st.button("✏️", key=f"em{i}", help="Edit"): st.session_state.editing_mentor = i; st.rerun()
            with cd:
                st.write("")
                if st.button("🗑", key=f"dm{i}", help="Delete"):
                    st.session_state.mentors.pop(i); st.session_state.matches = {}
                    if st.session_state.editing_mentor == i: st.session_state.editing_mentor = None
                    st.rerun()
            if st.session_state.editing_mentor == i:
                with st.form(f"edit_mentor_{i}"):
                    st.markdown(f"**Editing: {m['name']}**")
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        nn = st.text_input("Full Name", value=m["name"])
                        nr = st.text_input("Role / Title", value=m["role"])
                        nl = st.text_input("Languages", value=m.get("languages",""))
                    with ec2:
                        na = st.text_input("Availability", value=m.get("availability",""))
                        nno = st.text_input("Note", value=m.get("note",""))
                    ne = st.text_area("Expertise", value=m["expertise"], height=80)
                    nb = st.text_area("Background", value=m.get("background",""), height=80)
                    sc1, sc2 = st.columns(2)
                    with sc1: save   = st.form_submit_button("💾 Save", type="primary", use_container_width=True)
                    with sc2: cancel = st.form_submit_button("Cancel", use_container_width=True)
                    if save:
                        st.session_state.mentors[i] = {"name":nn,"role":nr,"expertise":ne,"background":nb,"availability":na,"languages":nl,"note":nno}
                        st.session_state.editing_mentor = None; st.session_state.matches = {}; st.rerun()
                    if cancel:
                        st.session_state.editing_mentor = None; st.rerun()

    # TAB 2 ───────────────────────────────────────────────────────────────────
    with tab2:
        st.markdown('<div class="step-header"><strong>👤 Step 2 — Register Participants</strong><br><span style="color:#666;font-size:.85rem">Use anonymised aliases only. Upload from Excel or add manually.</span></div>', unsafe_allow_html=True)
        _upload_excel_ui("Participants", make_participant_template, excel_to_participants, "Participant_Template.xlsx", "participants", "participant")

        with st.expander("➕ Add New Participant Manually", expanded=len(st.session_state.participants)==0):
            with st.form("participant_form", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                with c1:
                    p_alias  = st.text_input("Alias / ID *", placeholder="e.g. Participant A")
                    p_gender = st.selectbox("Gender", ["Female","Male","Prefer not to say","Other"])
                with c2:
                    p_age  = st.selectbox("Age group", ["Teens","20s","30s","40s","50s","60s+"])
                    p_week = st.number_input("Programme week", min_value=1, max_value=52, value=1)
                with c3:
                    p_arrival = st.text_input("Time in programme", placeholder="e.g. 3 months")
                p_profile = st.text_area("Profile & needs *", placeholder="Describe situation, challenges, goals. Use aliases only — no real names.", height=150)
                if st.form_submit_button("Add Participant", type="primary", use_container_width=True):
                    if p_alias and p_profile:
                        st.session_state.participants.append({"alias":p_alias,"gender":p_gender,"age_group":p_age,"arrival":p_arrival,"programme_week":p_week,"profile":p_profile})
                        st.rerun()
                    else:
                        st.warning("Please fill in Alias and Profile.")

        st.divider()
        st.subheader(f"Registered Participants ({len(st.session_state.participants)})")
        if not st.session_state.participants:
            st.info("No participants yet. Upload Excel above, add manually, or use Load Demo Data.")
        for i, p in enumerate(st.session_state.participants):
            preview = p["profile"][:200] + "..." if len(p["profile"]) > 200 else p["profile"]
            card = f'<div class="record-card" style="border-left-color:#9b59b6"><div style="font-weight:800;font-size:.95rem;margin-bottom:4px">{p["alias"]} <span style="font-weight:400;color:#555;font-size:.82rem">{p["age_group"]} · {p["gender"]} · {p["arrival"]} · Week {p["programme_week"]}</span></div><div style="color:#444;font-size:.84rem">{preview}</div></div>'
            cc, ce, cd = st.columns([5,1,1])
            with cc: st.markdown(card, unsafe_allow_html=True)
            with ce:
                st.write("")
                if st.button("✏️", key=f"ep{i}", help="Edit"): st.session_state.editing_participant = i; st.rerun()
            with cd:
                st.write("")
                if st.button("🗑", key=f"dp{i}", help="Delete"):
                    st.session_state.participants.pop(i); st.session_state.matches = {}
                    if st.session_state.editing_participant == i: st.session_state.editing_participant = None
                    st.rerun()
            if st.session_state.editing_participant == i:
                with st.form(f"edit_participant_{i}"):
                    st.markdown(f"**Editing: {p['alias']}**")
                    ec1, ec2, ec3 = st.columns(3)
                    g_opts = ["Female","Male","Prefer not to say","Other"]
                    a_opts = ["Teens","20s","30s","40s","50s","60s+"]
                    with ec1:
                        na = st.text_input("Alias / ID", value=p["alias"])
                        ng = st.selectbox("Gender", g_opts, index=g_opts.index(p["gender"]) if p["gender"] in g_opts else 0)
                    with ec2:
                        nag = st.selectbox("Age group", a_opts, index=a_opts.index(p["age_group"]) if p["age_group"] in a_opts else 0)
                        nw  = st.number_input("Programme week", min_value=1, max_value=52, value=p["programme_week"])
                    with ec3:
                        narr = st.text_input("Time in programme", value=p["arrival"])
                    np_ = st.text_area("Profile & needs", value=p["profile"], height=150)
                    sc1, sc2 = st.columns(2)
                    with sc1: save   = st.form_submit_button("💾 Save", type="primary", use_container_width=True)
                    with sc2: cancel = st.form_submit_button("Cancel", use_container_width=True)
                    if save:
                        st.session_state.participants[i] = {"alias":na,"gender":ng,"age_group":nag,"arrival":narr,"programme_week":nw,"profile":np_}
                        st.session_state.editing_participant = None; st.session_state.matches = {}; st.rerun()
                    if cancel:
                        st.session_state.editing_participant = None; st.rerun()

    # TAB 3 ───────────────────────────────────────────────────────────────────
    with tab3:
        st.markdown('<div class="step-header"><strong>🤖 Step 3 — AI Matching</strong><br><span style="color:#666;font-size:.85rem">AI analyses each participant\'s needs and finds the best mentor.</span></div>', unsafe_allow_html=True)
        mentors      = st.session_state.mentors
        participants = st.session_state.participants
        if not mentors:   st.warning("No mentors registered. Go to Step 1.")
        elif not participants: st.warning("No participants registered. Go to Step 2.")
        else:
            cb1, cb2 = st.columns(2)
            with cb1: match_all     = st.button("🤖 Match All Participants", type="primary", use_container_width=True)
            with cb2: clear_matches = st.button("🔄 Clear Matches", use_container_width=True)
            if clear_matches:
                st.session_state.matches = {}; st.rerun()
            if match_all:
                st.session_state.matches = {}
                prog = st.progress(0, text="Analysing and matching...")
                for idx, p in enumerate(participants):
                    with st.spinner(f"Matching {p['alias']}..."):
                        st.session_state.matches[idx] = analyse_and_match(client, p, mentors)
                    prog.progress((idx+1)/len(participants))
                prog.empty()
                for idx, r in st.session_state.matches.items():
                    if r.get("safeguarding_note"):
                        st.error(f"WELLBEING ALERT — {participants[idx]['alias']}: {r['safeguarding_note']}")
                st.success(f"All {len(participants)} participants matched!"); st.rerun()

            matches = st.session_state.matches
            if matches:
                c1, c2, c3, c4 = st.columns(4)
                urgent    = sum(1 for r in matches.values() if r.get("urgency")=="high")
                safeguard = sum(1 for r in matches.values() if r.get("safeguarding_note"))
                avg_score = int(sum(r.get("match_score",0) for r in matches.values())/len(matches))
                sf_color  = "#ea4335" if safeguard else "#34a853"
                with c1: st.markdown(f'<div class="stat-card"><div class="stat-num" style="color:#1b3a2d">{len(matches)}</div><div class="stat-label">Matched</div></div>', unsafe_allow_html=True)
                with c2: st.markdown(f'<div class="stat-card"><div class="stat-num" style="color:#ea4335">{urgent}</div><div class="stat-label">Priority</div></div>', unsafe_allow_html=True)
                with c3: st.markdown(f'<div class="stat-card"><div class="stat-num" style="color:{sf_color}">{safeguard}</div><div class="stat-label">Wellbeing Alerts</div></div>', unsafe_allow_html=True)
                with c4: st.markdown(f'<div class="stat-card"><div class="stat-num" style="color:#2e7d52">{avg_score}%</div><div class="stat-label">Avg Score</div></div>', unsafe_allow_html=True)
                st.write(""); st.subheader("Match Results")
                order = {"high":0,"medium":1,"low":2}
                for idx in sorted(matches, key=lambda x: order.get(matches[x].get("urgency","low"),2)):
                    r = matches[idx]; p = participants[idx]
                    midx  = r.get("best_match_index",0)
                    midx2 = r.get("second_match_index",1)
                    mentor  = mentors[midx]  if midx  < len(mentors) else mentors[0]
                    mentor2 = mentors[midx2] if midx2 < len(mentors) else mentors[0]
                    urg = r.get("urgency","low")
                    urg_map = {"high":("#fce8e6","#c0392b","Red - Priority"),"medium":("#fff8e1","#856404","Amber - Medium"),"low":("#e6f4ea","#1e7e34","Green - Stable")}
                    ub, uc, ul = urg_map.get(urg, ("#f5f5f5","#555","Unknown"))
                    tags  = "".join([f'<span class="tag tag-pink">{n}</span>' for n in r.get("need_categories",[])])
                    sf_html = f'<div class="alert" style="margin:8px 0"><strong>Wellbeing Alert:</strong> {r["safeguarding_note"]}</div>' if r.get("safeguarding_note") else ""
                    plan  = to_str(r.get("session_plan","")).replace("\n","<br>")
                    card  = f'<div class="match-card"><div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:10px"><div>'
                    card += f'<span style="font-weight:900;font-size:1.05rem">👤 {p["alias"]}</span> &nbsp;to&nbsp; <span style="font-weight:900;font-size:1.05rem;color:#1b3a2d">🤝 {mentor["name"]}</span> &nbsp;'
                    card += f'<span style="background:{ub};color:{uc};padding:2px 10px;border-radius:12px;font-size:11px;font-weight:700">{ul}</span>'
                    card += f'</div><div style="text-align:right"><div style="font-size:1.8rem;font-weight:900;color:#1b3a2d">{r.get("match_score",0)}%</div><div style="font-size:.72rem;color:#666">match</div></div></div>'
                    card += sf_html
                    if tags: card += f'<div style="margin-bottom:8px">{tags}</div>'
                    card += f'<div style="color:#333;font-size:.86rem;margin-bottom:6px"><strong>Primary need:</strong> {to_str(r.get("primary_need",""))}</div>'
                    card += f'<div style="color:#444;font-size:.85rem;margin-bottom:8px"><strong>Why this match:</strong> {to_str(r.get("match_reason",""))}</div>'
                    card += f'<div style="color:#444;font-size:.84rem;margin-bottom:6px"><strong>First session plan:</strong><br><div style="padding-left:12px">{plan}</div></div>'
                    card += f'<div style="color:#444;font-size:.84rem;margin-bottom:6px"><strong>4-week goal:</strong> {to_str(r.get("four_week_goal",""))}</div>'
                    card += f'<div style="color:#777;font-size:.8rem">Sessions: {r.get("mentoring_hours_per_week",1)}h/wk &nbsp;|&nbsp; Backup: {mentor2["name"]} &nbsp;|&nbsp; {mentor.get("availability","")}</div>'
                    if r.get("coordinator_note"): card += f'<div style="color:#555;font-size:.8rem;font-style:italic;margin-top:4px">Note: {to_str(r["coordinator_note"])}</div>'
                    card += '</div>'
                    st.markdown(card, unsafe_allow_html=True)
            elif mentors and participants:
                st.info("Click Match All Participants to run AI matching.")

    # TAB 4 ───────────────────────────────────────────────────────────────────
    with tab4:
        st.markdown('<div class="step-header"><strong>📅 Step 4 — Generate Weekly Schedule</strong><br><span style="color:#666;font-size:.85rem">Generate the full weekly schedule ready to share with the team.</span></div>', unsafe_allow_html=True)
        if not st.session_state.matches:
            st.warning("Complete Step 3 first.")
        else:
            if st.button("📅 Generate Schedule", type="primary"):
                with st.spinner("Generating schedule..."):
                    st.session_state.schedule = generate_schedule(client, st.session_state.participants, st.session_state.matches, st.session_state.mentors)
            if st.session_state.schedule:
                st.markdown(f'<div class="schedule-block">{st.session_state.schedule}</div>', unsafe_allow_html=True)
                week = st.session_state.participants[0].get("programme_week","X") if st.session_state.participants else "X"
                st.download_button("⬇️ Download Schedule", data=st.session_state.schedule, file_name=f"MentoringSchedule_W{week}.txt", mime="text/plain")

    render_footer()

if __name__ == "__main__":
    main()
