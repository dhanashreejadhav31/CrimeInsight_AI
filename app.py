import hashlib
import html
import json
import os
import re
import tempfile
from datetime import datetime
from pathlib import Path

import streamlit as st
from faster_whisper import WhisperModel

st.set_page_config(page_title="CrimeInsight AI", page_icon="◈", layout="wide")


CATEGORY_RULES = {
    "Robbery": ["robbery", "robbed", "snatched", "snatching", "stolen by force", "threatened and took", "loot", "looted"],
    "Theft": ["theft", "stolen", "stealing", "burgled", "burglary", "pickpocket", "missing my phone", "took my"],
    "Assault": ["assault", "attacked", "attack", "beaten", "hit me", "physical violence", "stabbed", "injured me", "fight"],
    "Domestic Violence": ["domestic violence", "my husband beats", "my wife beats", "partner hit", "family violence", "abused me at home"],
    "Cybercrime": ["cybercrime", "online fraud", "cyber fraud", "otp", "unauthorized transaction", "upi fraud", "phishing", "hacked", "fake link", "digital arrest"],
    "Harassment": ["harassment", "stalking", "stalker", "threatening messages", "blackmail", "molest", "sexual harassment"],
    "Missing Person": ["missing person", "missing", "not returned", "disappeared", "cannot find", "can't find"],
    "Accident": ["road accident", "traffic accident", "crash", "collision", "vehicle hit", "hit and run"],
    "Kidnapping": ["kidnapped", "abducted", "taken against", "forcibly taken"],
    "Threat": ["threatened", "threatening", "death threat", "will kill", "threat to life"],
}
INSIGHT_PATTERNS = {
    "Incident date/time": r"\b(?:today|yesterday|last night|this morning|at around \d{1,2}(?::\d{2})?\s?(?:am|pm)?|\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)\b",
    "Phone / contact number": r"\b(?:\+?\d[\d\s-]{8,}\d)\b",
    "Money / loss amount": r"\b(?:₹|rs\.?|rupees?|inr)\s?\d[\d,]*(?:\.\d{1,2})?\b|\b\d[\d,]*(?:\.\d{1,2})?\s?(?:rupees?|rs\.?|inr)\b",
}
INSIGHT_NOT_DETECTED = (
    "not detected",
    "no listed indicator detected",
    "not confidently detected",
)


def render_styles():
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --navy-950: #07111f;
            --navy-900: #0b1727;
            --navy-800: #112238;
            --navy-700: #1a3047;
            --teal-500: #35c6b0;
            --teal-400: #5cdbc5;
            --ink-100: #e8f0f5;
            --ink-300: #a7b8c8;
            --ink-500: #7e93a7;
        }
        .stApp {
            background: radial-gradient(ellipse at 68% -12%, #163044 0%, var(--navy-950) 43%);
            color: var(--ink-100);
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0d1b2c 0%, #091422 100%);
            border-right: 1px solid rgba(151, 180, 199, 0.12);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }
        .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
        h1, h2, h3 { letter-spacing: -0.035em; color: var(--ink-100); }
        h1 { font-weight: 680; }
        p, label, [data-testid="stCaptionContainer"] { color: var(--ink-300); }
        [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(20, 42, 62, .96), rgba(13, 29, 45, .96));
            border: 1px solid rgba(131, 171, 190, .16);
            border-radius: 14px;
            padding: 1rem 1.15rem;
            min-height: 112px;
        }
        [data-testid="stMetricLabel"] { color: var(--ink-300); }
        [data-testid="stMetricValue"] { color: var(--ink-100); font-size: 1.55rem; }
        [data-testid="stFileUploader"] section {
            background: rgba(15, 34, 52, .72);
            border: 1px dashed rgba(92, 219, 197, .42);
            border-radius: 14px;
        }
        [data-testid="stAudio"] { border-radius: 12px; }
        div.stButton > button[kind="primary"] {
            background: linear-gradient(110deg, #27a995, #35c6b0);
            border: 0;
            color: #06151d;
            font-weight: 700;
            border-radius: 9px;
            min-height: 2.8rem;
        }
        div.stButton > button, div.stDownloadButton > button {
            border-radius: 9px;
            border: 1px solid rgba(131, 171, 190, .24);
        }
        div[data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--teal-400);
            border-bottom-color: var(--teal-400);
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid rgba(131, 171, 190, .15);
            border-radius: 12px;
            overflow: hidden;
        }
        .brand-lockup {
            font-size: 1.15rem;
            font-weight: 750;
            letter-spacing: -.025em;
            color: var(--ink-100);
        }
        .brand-mark { color: var(--teal-400); margin-right: .45rem; }
        .eyebrow {
            color: var(--teal-400);
            font-size: .73rem;
            font-weight: 700;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .hero-panel, .workspace-panel {
            background: linear-gradient(145deg, rgba(17, 38, 57, .94), rgba(12, 27, 42, .94));
            border: 1px solid rgba(131, 171, 190, .15);
            border-radius: 16px;
            padding: 1.2rem 1.35rem;
        }
        .hero-panel { margin: .5rem 0 1.25rem; }
        .hero-panel p { margin: .35rem 0 0; }
        .section-kicker {
            color: var(--ink-500);
            font-size: .78rem;
            font-weight: 650;
            letter-spacing: .1em;
            text-transform: uppercase;
        }
        .transcript-evidence {
            background: rgba(18, 40, 58, .72);
            border-left: 3px solid var(--teal-500);
            border-radius: 0 9px 9px 0;
            padding: .8rem 1rem;
            margin: .5rem 0;
        }
        .transcript-evidence small { color: var(--teal-400); }
        .transcript-evidence p { color: var(--ink-100); margin: .25rem 0 0; }
        @media (max-width: 700px) {
            .block-container { padding: 1.2rem 1rem 2rem; }
            .hero-panel, .workspace-panel { padding: 1rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner="Loading speech model…")
def load_model(model_size: str):
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def classify(text):
    lowered = text.lower()
    scores = {
        category: sum(1 for term in terms if term in lowered)
        for category, terms in CATEGORY_RULES.items()
    }
    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "Other / Needs Review", 0, []
    evidence = [term for term in CATEGORY_RULES[best] if term in lowered]
    return best, scores[best], evidence[:5]


def extract_fields(text):
    fields = {}
    for label, pattern in INSIGHT_PATTERNS.items():
        matches = re.findall(pattern, text, flags=re.IGNORECASE)
        if matches:
            fields[label] = list(dict.fromkeys(match.strip() for match in matches))[:5]

    lowered = text.lower()
    weapon_terms = ["gun", "pistol", "knife", "blade", "iron rod", "weapon"]
    found_weapons = [weapon for weapon in weapon_terms if weapon in lowered]
    fields["Weapon mentioned"] = found_weapons or "Not detected"

    urgency_terms = [
        "right now",
        "still here",
        "help immediately",
        "life threat",
        "bleeding",
        "seriously injured",
        "in danger",
    ]
    fields["Immediate danger indicators"] = [
        term for term in urgency_terms if term in lowered
    ] or "No listed indicator detected"

    location_match = re.search(
        r"\b(?:at|near|in|outside|opposite)\s+([A-Z][A-Za-z0-9' -]{2,50})(?:,|\.|\b(?:and|where|when|my|the)\b)",
        text,
    )
    fields["Possible location phrase"] = (
        location_match.group(1).strip()
        if location_match
        else "Not confidently detected"
    )
    return fields


def process_audio(upload, model_size, status=None):
    def update_status(label):
        if status is not None:
            status.update(label=label, state="running")

    suffix = Path(upload.name).suffix.lower()
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temporary_file:
        temporary_file.write(upload.getvalue())
        audio_path = temporary_file.name

    try:
        update_status("Loading local speech model…")
        model = load_model(model_size)
        update_status("Transcribing the original recording…")
        original_segments, info = model.transcribe(
            audio_path, task="transcribe", beam_size=5, vad_filter=True
        )
        original_segments = list(original_segments)
        original = " ".join(segment.text.strip() for segment in original_segments).strip()
        if not original:
            raise ValueError("No speech was detected. Try a clearer audio recording.")

        if info.language != "en":
            update_status("Translating the transcript into English…")
            english_segments, _ = model.transcribe(
                audio_path, task="translate", beam_size=5, vad_filter=True
            )
            english_segments = list(english_segments)
            translated = " ".join(segment.text.strip() for segment in english_segments).strip()
        else:
            english_segments = original_segments
            translated = original

        update_status("Extracting review clues…")
        category, rule_score, evidence = classify(translated)
        insights = extract_fields(translated)
        return {
            "file_name": upload.name,
            "detected_language": info.language,
            "language_probability": round(float(info.language_probability), 3),
            "transcript_original": original,
            "transcript_english": translated,
            "transcript_segments": [
                {
                    "start": float(segment.start),
                    "end": float(segment.end),
                    "text": segment.text.strip(),
                }
                for segment in english_segments
            ],
            "complaint_category": category,
            "category_rule_match_count": rule_score,
            "category_evidence_terms": evidence,
            "additional_insights": insights,
            "review_required": True,
            "generated_at_utc": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        }
    finally:
        try:
            os.remove(audio_path)
        except OSError:
            pass


def insight_values(value):
    values = value if isinstance(value, list) else [value]
    return [
        str(item)
        for item in values
        if item and not any(marker in str(item).lower() for marker in INSIGHT_NOT_DETECTED)
    ]


def locate_evidence(result, phrase):
    transcript = result["transcript_english"]
    match_start = transcript.casefold().find(phrase.casefold())
    segments = result.get("transcript_segments", [])
    cursor = 0

    for segment in segments:
        segment_text = segment["text"]
        segment_start = cursor
        segment_end = segment_start + len(segment_text)
        if match_start >= 0 and match_start < segment_end and match_start + len(phrase) > segment_start:
            return f"{format_timestamp(segment['start'])}–{format_timestamp(segment['end'])}", segment_text
        cursor = segment_end + 1

    if match_start >= 0:
        start = max(0, match_start - 65)
        end = min(len(transcript), match_start + len(phrase) + 65)
        return "Transcript", transcript[start:end].strip()
    return "Not aligned", "Exact text not located in the transcript. Verify manually."


def format_timestamp(seconds):
    total_seconds = max(0, int(seconds))
    return f"{total_seconds // 60:02d}:{total_seconds % 60:02d}"


def build_intelligence_rows(result):
    rows = []
    for field, value in result["additional_insights"].items():
        values = insight_values(value)
        rows.append(
            {
                "Intelligence field": field,
                "Extracted value": "; ".join(values) if values else str(value),
                "Review status": "Candidate clue" if values else "Not detected",
            }
        )
    return rows


def build_lead_rows(result):
    rows = []
    for field, value in result["additional_insights"].items():
        for extracted_value in insight_values(value):
            timestamp, excerpt = locate_evidence(result, extracted_value)
            rows.append(
                {
                    "Candidate lead": field,
                    "Extracted value": extracted_value,
                    "Transcript time": timestamp,
                    "Evidence excerpt": excerpt,
                }
            )
    return rows


def build_signal_counts(result):
    return [
        {"Signal": field, "Extracted values": len(values)}
        for field, value in result["additional_insights"].items()
        if (values := insight_values(value))
    ]


def build_text_report(result):
    insight_lines = []
    for field, value in result["additional_insights"].items():
        values = insight_values(value)
        insight_lines.append(f"- {field}: {', '.join(values) if values else str(value)}")

    category_evidence = ", ".join(result["category_evidence_terms"]) or "No matching terms"
    lead_lines = [
        f"- {lead['Candidate lead']}: {lead['Extracted value']} "
        f"[{lead['Transcript time']}] \"{lead['Evidence excerpt']}\""
        for lead in build_lead_rows(result)
    ] or ["- No listed candidate leads were detected."]
    return "\n".join(
        [
            "CRIMEINSIGHT AI — INCIDENT REVIEW",
            "=" * 40,
            f"Recording: {result['file_name']}",
            f"Generated (UTC): {result['generated_at_utc']}",
            f"Detected language: {result['detected_language']}",
            f"Language confidence: {result['language_probability']:.0%}",
            f"Rule-based category: {result['complaint_category']}",
            f"Category evidence terms: {category_evidence}",
            "",
            "STRUCTURED INTELLIGENCE",
            *insight_lines,
            "",
            "EVIDENCE-LINKED CANDIDATE LEADS",
            *lead_lines,
            "",
            "ENGLISH TRANSCRIPT",
            result["transcript_english"],
            "",
            "ORIGINAL TRANSCRIPT",
            result["transcript_original"],
            "",
            "Decision-support output only. Verify every extracted field against the recording.",
        ]
    )


def render_sidebar():
    with st.sidebar:
        st.markdown(
            '<div class="brand-lockup"><span class="brand-mark">◈</span>CrimeInsight AI</div>',
            unsafe_allow_html=True,
        )
        st.caption("Audio intelligence workspace")
        st.markdown('<div class="section-kicker">Workspace</div>', unsafe_allow_html=True)
        section = st.radio(
            "Workspace navigation",
            ["Overview", "Intelligence", "Transcript", "Analytics", "Export"],
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.markdown('<div class="section-kicker">Processing</div>', unsafe_allow_html=True)
        model_size = st.selectbox(
            "Whisper model",
            ["base", "small", "medium"],
            index=0,
            help="Base is quickest; medium may improve transcription quality but needs more time and memory.",
        )
        st.caption("Model downloads on first use. Audio processing runs locally.")
        st.markdown("---")
        st.caption(
            "For analyst review only. Verify all extracted information against the source recording."
        )
    return section, model_size


def render_audio_workspace(model_size, expanded):
    with st.expander("Audio workspace", expanded=expanded):
        st.markdown("Upload a complaint recording to create a reviewable incident brief.")
        audio = st.file_uploader(
            "Choose a WAV or MP3 recording",
            type=["wav", "mp3"],
            key="audio_upload",
        )
        if audio is None:
            st.caption("Supported formats: WAV and MP3. Files are processed locally.")
            return

        audio_bytes = audio.getvalue()
        upload_hash = hashlib.sha256(audio_bytes).hexdigest()
        previous_hash = st.session_state.get("current_audio_hash")
        if previous_hash != upload_hash:
            st.session_state["current_audio_hash"] = upload_hash
            st.session_state.pop("analysis_result", None)

        st.audio(audio_bytes, format=audio.type)
        st.caption(f"Selected recording · {audio.name} · {len(audio_bytes) / 1024:.0f} KB")
        if st.button("Analyze recording", type="primary", use_container_width=True):
            with st.status("Preparing analysis…", expanded=True) as status:
                try:
                    result = process_audio(audio, model_size, status)
                    st.session_state["analysis_result"] = result
                    status.update(label="Analysis ready for review", state="complete", expanded=False)
                except Exception as error:
                    status.update(label="Analysis failed", state="error", expanded=True)
                    st.error(f"Could not process this audio: {error}")


def render_overview(result):
    st.markdown('<div class="eyebrow">Incident overview</div>', unsafe_allow_html=True)
    st.subheader("Analysis summary")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Rule-based category", result["complaint_category"])
    metric_columns[1].metric("Detected language", result["detected_language"].upper())
    metric_columns[2].metric("Language confidence", f'{result["language_probability"]:.0%}')
    metric_columns[3].metric(
        "Human review",
        "Required" if result["review_required"] else "Not required",
    )
    st.info(
        "The category is assigned with transparent keyword rules. Its match count is not a probability "
        "or validated model confidence."
    )
    st.markdown("#### Incident brief")
    st.markdown(
        f"""
        <div class="hero-panel">
            <div class="section-kicker">Source recording</div>
            <strong>{html.escape(result['file_name'])}</strong>
            <p>Generated {result['generated_at_utc']} · {result['detected_language'].upper()} detected</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Confirm all extracted clues and the transcript against the original audio before acting.")


def render_intelligence(result):
    st.markdown('<div class="eyebrow">Structured findings</div>', unsafe_allow_html=True)
    st.subheader("Intelligence review")
    st.caption("Extracted values are candidate clues, not confirmed facts.")
    st.dataframe(build_intelligence_rows(result), hide_index=True, use_container_width=True)

    st.markdown("#### Investigation leads")
    leads = build_lead_rows(result)
    if leads:
        st.dataframe(leads, hide_index=True, use_container_width=True)
    else:
        st.info("No listed candidate leads were detected in this recording.")

    st.markdown("#### Category evidence")
    evidence = result["category_evidence_terms"]
    if evidence:
        st.write(" · ".join(f"`{term}`" for term in evidence))
    else:
        st.info("No matching category terms. Manual review is required.")


def render_transcript(result):
    st.markdown('<div class="eyebrow">Source review</div>', unsafe_allow_html=True)
    st.subheader("Evidence-linked transcript")
    st.caption("Timestamps come from the speech model. Excerpts are transcript evidence, not verified facts.")
    st.text_area(
        "English transcript",
        result["transcript_english"],
        height=220,
        disabled=True,
    )
    with st.expander("View transcript in the detected language"):
        st.text_area(
            "Original transcript",
            result["transcript_original"],
            height=220,
            disabled=True,
        )

    st.markdown("#### Candidate clues in context")
    leads = build_lead_rows(result)
    if not leads:
        st.info("No candidate clues were detected to link to transcript evidence.")
        return
    for lead in leads:
        st.markdown(
            f"""
            <div class="transcript-evidence">
                <small>{html.escape(lead['Transcript time'])} · {html.escape(lead['Candidate lead'])}</small>
                <p>{html.escape(lead['Evidence excerpt'])}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_analytics(result):
    st.markdown('<div class="eyebrow">Current recording</div>', unsafe_allow_html=True)
    st.subheader("Signal analytics")
    st.caption(
        "Counts represent extracted values in this recording only. They are not confirmed incident frequency or model confidence."
    )
    signal_counts = build_signal_counts(result)
    if signal_counts:
        st.bar_chart(
            signal_counts,
            x="Signal",
            y="Extracted values",
            horizontal=True,
            use_container_width=True,
        )
    else:
        st.info("No structured signals were detected to chart.")


def render_exports(result):
    st.markdown('<div class="eyebrow">Case materials</div>', unsafe_allow_html=True)
    st.subheader("Export analysis")
    st.caption("Exports contain this recording's current analysis and should be handled as sensitive data.")
    json_report = json.dumps(result, indent=2, ensure_ascii=False)
    text_report = build_text_report(result)
    json_column, report_column = st.columns(2)
    with json_column:
        st.download_button(
            "Download structured JSON",
            json_report,
            file_name="crime_insight_report.json",
            mime="application/json",
            use_container_width=True,
        )
    with report_column:
        st.download_button(
            "Download review report",
            text_report,
            file_name="crime_insight_report.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with st.expander("Preview report contents"):
        st.text(text_report)


def main():
    render_styles()
    section, model_size = render_sidebar()
    st.markdown('<div class="eyebrow">Local audio intelligence · Human-led review</div>', unsafe_allow_html=True)
    st.title("CrimeInsight AI")
    st.markdown(
        "Turn a complaint recording into a structured, evidence-linked brief for analyst review."
    )
    render_audio_workspace(model_size, expanded=section == "Overview")

    result = st.session_state.get("analysis_result")
    if not result:
        if section == "Overview":
            st.markdown(
                """
                <div class="workspace-panel">
                    <div class="section-kicker">Ready for a recording</div>
                    <h3>Start with the source audio</h3>
                    <p>Upload a WAV or MP3 above. The app transcribes locally, translates non-English audio,
                    and presents rule-based clues for human verification.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.info("No analysis is available yet. Upload a recording in the Audio workspace to begin.")
        return

    if section == "Overview":
        render_overview(result)
    elif section == "Intelligence":
        render_intelligence(result)
    elif section == "Transcript":
        render_transcript(result)
    elif section == "Analytics":
        render_analytics(result)
    elif section == "Export":
        render_exports(result)


if __name__ == "__main__":
    main()
