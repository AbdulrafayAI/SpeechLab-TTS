# SpeechLab - Text to Speech

A clean, practical Text-to-Speech web app built with **Python** and **Streamlit**.

Convert written text into natural speech, download audio, and keep a local history of generations. Designed as a portfolio-friendly project that runs locally with minimal setup.

## Features

- Text editor with live statistics (characters, words, sentences, estimated duration)
- Online synthesis with **gTTS** (Google Text-to-Speech)
- Offline synthesis with **pyttsx3** (system voices, no internet)
- Multi-language support (English, Urdu, Hindi, Arabic, Spanish, French, and more)
- English accent options (US, UK, Australia, India, etc.)
- Slow speech mode and offline rate control
- Upload `.txt` files
- Sample texts for quick demos
- Audio playback and MP3/WAV download
- Local generation history (replay, download, clear)
- Dark UI theme via Streamlit config
- No API keys required

## Screenshots

Add your own screenshots here after running the app:

```text
docs/screenshot-workspace.png
docs/screenshot-history.png
```

## Tech stack

| Layer        | Technology                          |
|-------------|--------------------------------------|
| Language    | Python 3.10+                         |
| UI          | Streamlit                            |
| Online TTS  | gTTS                                 |
| Offline TTS | pyttsx3                              |

## Project structure

```text
simple-tts/
├── app.py                 # Main application
├── requirements.txt       # Dependencies
├── .streamlit/config.toml # Theme
├── output/                # Generated audio + history (gitignored)
├── LICENSE
└── README.md
```

## Requirements

- Python 3.10 or newer (3.11 / 3.12 recommended on Windows)
- Internet connection for gTTS
- System TTS voices for pyttsx3 (usually available by default on Windows)

## Installation and run (Windows)

```powershell
# Clone or unzip the project, then:
cd simple-tts

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the URL shown in the terminal (default: http://localhost:8501).

### If virtual environment activation fails

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

## Installation and run (macOS / Linux)

```bash
cd simple-tts
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Usage

1. Enter or paste text, or upload a `.txt` file.
2. Choose engine, language, and speech options in the sidebar.
3. Click **Generate speech**.
4. Play audio in the browser or download the file.
5. Use **History** on the right to replay older generations.

## Notes

- **gTTS** requires internet and may be rate-limited if overused.
- **pyttsx3** works offline and uses installed system voices. Quality depends on the OS.
- Generated files are stored in the local `output/` folder and are not committed to git.
- Keep individual texts under about 5000 characters for reliable synthesis.

## Possible improvements

- Waveform visualization
- Batch processing for multiple files
- SSML support for advanced prosody
- Docker packaging
- Unit tests for text statistics and history helpers

## License

MIT License. See [LICENSE](LICENSE).
