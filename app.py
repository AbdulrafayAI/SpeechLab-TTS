"""
SpeechLab - Text to Speech
Python + Streamlit + gTTS (online) + pyttsx3 (offline fallback)
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

import streamlit as st
from gtts import gTTS

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except Exception:
    HAS_PYTTSX3 = False

ROOT = Path(__file__).parent
OUTPUT = ROOT / "output"
HISTORY_FILE = OUTPUT / "history.json"
OUTPUT.mkdir(exist_ok=True)

# Display name -> (gTTS lang code, sample text in that language)
LANGUAGES = {
    "English": (
        "en",
        "Welcome to SpeechLab. This application converts written text into natural speech using Python.",
    ),
    "Urdu": (
        "ur",
        "خوش آمدید۔ یہ ایک متن سے آواز بنانے والی ایپلی کیشن ہے۔ آپ یہاں اردو میں لکھیں تاکہ آواز بھی اردو میں آئے۔",
    ),
    "Hindi": (
        "hi",
        "नमस्ते। यह एक टेक्स्ट टू स्पीच एप्लिकेशन है। सही आवाज़ के लिए कृपया हिंदी में लिखें।",
    ),
    "Arabic": (
        "ar",
        "مرحباً. هذا تطبيق لتحويل النص إلى كلام. اكتب باللغة العربية لتحصل على نطق صحيح.",
    ),
    "Spanish": (
        "es",
        "Bienvenido a SpeechLab. Esta aplicación convierte texto escrito en voz natural.",
    ),
    "French": (
        "fr",
        "Bienvenue sur SpeechLab. Cette application convertit le texte en parole naturelle.",
    ),
    "German": (
        "de",
        "Willkommen bei SpeechLab. Diese Anwendung wandelt geschriebenen Text in natürliche Sprache um.",
    ),
    "Italian": (
        "it",
        "Benvenuto in SpeechLab. Questa applicazione converte il testo scritto in parlato naturale.",
    ),
    "Portuguese": (
        "pt",
        "Bem-vindo ao SpeechLab. Este aplicativo converte texto escrito em fala natural.",
    ),
    "Turkish": (
        "tr",
        "SpeechLab'e hos geldiniz. Bu uygulama yazili metni dogal konusmaya donusturur.",
    ),
    "Chinese (Mandarin)": (
        "zh-CN",
        "欢迎使用 SpeechLab。这是一个文字转语音应用程序。请用中文输入以获得正确的发音。",
    ),
    "Japanese": (
        "ja",
        "SpeechLabへようこそ。これはテキスト読み上げアプリです。正しい発音のため、日本語で入力してください。",
    ),
    "Korean": (
        "ko",
        "SpeechLab에 오신 것을 환영합니다. 이것은 텍스트 음성 변환 앱입니다. 정확한 발음을 위해 한국어로 입력하세요.",
    ),
    "Russian": (
        "ru",
        "Добро пожаловать в SpeechLab. Это приложение преобразует текст в естественную речь.",
    ),
    "Bengali": (
        "bn",
        "SpeechLab-এ স্বাগতম। এটি একটি টেক্সট টু স্পিচ অ্যাপ্লিকেশন। সঠিক উচ্চারণের জন্য বাংলায় লিখুন।",
    ),
    "Indonesian": (
        "id",
        "Selamat datang di SpeechLab. Aplikasi ini mengubah teks tertulis menjadi ucapan alami.",
    ),
    "Dutch": (
        "nl",
        "Welkom bij SpeechLab. Deze applicatie zet geschreven tekst om in natuurlijke spraak.",
    ),
    "Polish": (
        "pl",
        "Witamy w SpeechLab. Ta aplikacja zamienia tekst na naturalna mowe.",
    ),
}

ACCENTS = {
    "Default (US)": "com",
    "United Kingdom": "co.uk",
    "Australia": "com.au",
    "Canada": "ca",
    "India": "co.in",
    "Ireland": "ie",
    "South Africa": "co.za",
}


def text_stats(text: str) -> dict:
    cleaned = text.strip()
    words = re.findall(r"\b\w+\b", cleaned, flags=re.UNICODE)
    sentences = [s for s in re.split(r"[.!?。！？]+", cleaned) if s.strip()]
    if not sentences and cleaned:
        sentences = [cleaned]
    wpm = 150
    seconds = (len(words) / wpm) * 60 if words else 0
    return {
        "characters": len(cleaned),
        "words": len(words),
        "sentences": len(sentences),
        "seconds": round(seconds, 1),
    }


def looks_like_english_only(text: str) -> bool:
    """True if text is mostly Latin letters (likely English) with almost no other scripts."""
    if not text.strip():
        return False
    latin = len(re.findall(r"[A-Za-z]", text))
    # CJK, Arabic, Devanagari, Hangul, Cyrillic ranges
    other = len(
        re.findall(
            r"[\u0600-\u06FF\u0900-\u097F\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF\u0400-\u04FF]",
            text,
        )
    )
    return latin > 10 and other == 0


def load_history() -> list:
    if not HISTORY_FILE.exists():
        return []
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []


def save_history(items: list) -> None:
    HISTORY_FILE.write_text(json.dumps(items[:30], indent=2), encoding="utf-8")


def add_history(title: str, filename: str, lang: str, engine: str, words: int) -> None:
    items = load_history()
    items.insert(
        0,
        {
            "id": hashlib.md5(f"{filename}{datetime.utcnow()}".encode()).hexdigest()[:10],
            "title": title[:80],
            "filename": filename,
            "language": lang,
            "engine": engine,
            "words": words,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        },
    )
    save_history(items)


def main() -> None:
    st.set_page_config(
        page_title="SpeechLab - Text to Speech",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.5rem; }
        div[data-testid="stMetricValue"] { font-size: 1.4rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("SpeechLab")
    st.caption("Text to Speech · Python · gTTS · Offline fallback")

    with st.sidebar:
        st.header("Settings")
        engine = st.radio(
            "Engine",
            ["gTTS (online)", "pyttsx3 (offline)"] if HAS_PYTTSX3 else ["gTTS (online)"],
            help="gTTS needs internet and speaks the language of your text. pyttsx3 is offline.",
        )

        language_name = st.selectbox("Language", list(LANGUAGES.keys()), index=0)
        lang_code, sample_text = LANGUAGES[language_name]

        tld = "com"
        slow = False
        rate = 175
        if engine.startswith("gTTS"):
            if language_name == "English":
                accent = st.selectbox("English accent", list(ACCENTS.keys()), index=0)
                tld = ACCENTS[accent]
            slow = st.checkbox("Slow speech", value=False)
        else:
            rate = st.slider("Speech rate (offline)", 100, 250, 175, 5)
            st.info(
                "Offline mode uses your system voice. "
                "It may not support every language well."
            )

        st.divider()
        st.subheader("Load sample for this language")
        if st.button("Insert sample text", use_container_width=True):
            st.session_state["text"] = sample_text
            st.rerun()

        st.divider()
        st.markdown("**Important**")
        st.write(
            "The speech language follows your **text**, not only the dropdown. "
            "For Japanese, write Japanese. For Chinese, write Chinese. "
            "English text with a Japanese voice will not sound like real Japanese."
        )

    left, right = st.columns([2, 1])

    with left:
        if "text" not in st.session_state:
            st.session_state["text"] = LANGUAGES["English"][1]

        text = st.text_area(
            "Enter text (write in the selected language)",
            value=st.session_state["text"],
            height=240,
            key="text_area",
            placeholder="Type text in the language you selected...",
        )
        st.session_state["text"] = text

        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("Clear", use_container_width=True):
                st.session_state["text"] = ""
                st.rerun()
        with c2:
            uploaded = st.file_uploader(
                "Upload .txt", type=["txt"], label_visibility="collapsed"
            )
        with c3:
            generate = st.button(
                "Generate speech", type="primary", use_container_width=True
            )

        if uploaded is not None:
            try:
                content = uploaded.read().decode("utf-8", errors="ignore")
                st.session_state["text"] = content
                st.rerun()
            except Exception:
                st.error("Could not read the uploaded file.")

        # Language mismatch warning
        non_latin_langs = {
            "Japanese",
            "Chinese (Mandarin)",
            "Korean",
            "Arabic",
            "Urdu",
            "Hindi",
            "Bengali",
            "Russian",
        }
        if (
            language_name in non_latin_langs
            and looks_like_english_only(text)
            and engine.startswith("gTTS")
        ):
            st.warning(
                f"Your text looks like English, but the language is set to **{language_name}**. "
                f"gTTS will try to read English letters with a {language_name} voice, "
                "which does not sound like real speech in that language. "
                "Click **Insert sample text** in the sidebar, or paste real "
                f"{language_name} text."
            )

        stats = text_stats(text)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Characters", stats["characters"])
        m2.metric("Words", stats["words"])
        m3.metric("Sentences", stats["sentences"])
        m4.metric("Est. duration", f"{stats['seconds']}s")

        if generate:
            if not text.strip():
                st.error("Please enter some text before generating speech.")
            elif stats["characters"] > 5000:
                st.error("Text is too long. Please keep it under 5000 characters.")
            else:
                with st.spinner("Generating speech..."):
                    try:
                        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        if engine.startswith("gTTS"):
                            path = OUTPUT / f"speech_{stamp}.mp3"
                            tts = gTTS(
                                text=text.strip(),
                                lang=lang_code,
                                slow=slow,
                                tld=tld if language_name == "English" else "com",
                            )
                            tts.save(str(path))
                            audio_format = "audio/mp3"
                            file_name = path.name
                            eng_name = "gTTS"
                        else:
                            if not HAS_PYTTSX3:
                                raise RuntimeError("pyttsx3 is not installed.")
                            path = OUTPUT / f"speech_{stamp}.wav"
                            offline = pyttsx3.init()
                            offline.setProperty("rate", rate)
                            offline.save_to_file(text.strip(), str(path))
                            offline.runAndWait()
                            audio_format = "audio/wav"
                            file_name = path.name
                            eng_name = "pyttsx3"

                        if not path.exists():
                            raise RuntimeError("Audio file was not created.")

                        st.success("Speech generated successfully.")
                        st.audio(str(path), format=audio_format)
                        with open(path, "rb") as f:
                            st.download_button(
                                "Download audio",
                                data=f,
                                file_name=file_name,
                                mime=audio_format,
                                use_container_width=True,
                            )
                        add_history(
                            title=text.strip()[:60] or file_name,
                            filename=file_name,
                            lang=language_name,
                            engine=eng_name,
                            words=stats["words"],
                        )
                    except Exception as e:
                        st.error(
                            "Speech generation failed. "
                            "For gTTS, check your internet connection. "
                            "You can also switch to the offline engine in the sidebar."
                        )
                        st.caption(str(e))

    with right:
        st.subheader("History")
        history = load_history()
        if not history:
            st.info("No generations yet. Create one to see it here.")
        else:
            for item in history[:12]:
                st.markdown(f"**{item['title']}**")
                st.caption(
                    f"{item['created_at']} · {item['language']} · "
                    f"{item['engine']} · {item['words']} words"
                )
                audio_path = OUTPUT / item["filename"]
                if audio_path.exists():
                    fmt = "audio/mp3" if audio_path.suffix == ".mp3" else "audio/wav"
                    st.audio(str(audio_path), format=fmt)
                    with open(audio_path, "rb") as f:
                        st.download_button(
                            "Download",
                            data=f,
                            file_name=item["filename"],
                            mime=fmt,
                            key=f"dl_{item['id']}",
                        )
                st.divider()

            if st.button("Clear history"):
                for item in history:
                    p = OUTPUT / item["filename"]
                    if p.exists():
                        try:
                            p.unlink()
                        except OSError:
                            pass
                save_history([])
                st.rerun()


if __name__ == "__main__":
    main()
