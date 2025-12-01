# tts_gradio_app.py
import gradio as gr
from gtts import gTTS
import tempfile
import os
from pydub import AudioSegment

def text_to_speech(text, lang, slow, bitrate_kbps):
    """
    Convert text to speech using gTTS and return the MP3 filepath.
    We also normalize the bitrate using pydub so audio is consistent.
    """
    if not text or text.strip() == "":
        return None, None

    # Create a temporary mp3 file
    temp_mp3 = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    temp_mp3.close()
    try:
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(temp_mp3.name)

        # Optionally convert/normalize bit rate or re-export (pydub)
        sound = AudioSegment.from_file(temp_mp3.name, format="mp3")
        out_mp3 = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        out_mp3.close()
        sound.export(out_mp3.name, format="mp3", bitrate=f"{bitrate_kbps}k")

        # Return path for gradio Audio and File components
        return out_mp3.name, out_mp3.name
    finally:
        # remove the original temporary file if different
        try:
            if os.path.exists(temp_mp3.name) and temp_mp3.name != out_mp3.name:
                os.remove(temp_mp3.name)
        except Exception:
            pass

# Helper list of common languages supported by gTTS
LANGS = {
    "English (US)": "en",
    "English (UK)": "en",
    "Hindi": "hi",
    "Tamil": "ta",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Malayalam": "ml",
    "Telugu": "te",
    "Kannada": "kn",
    "Bengali": "bn",
    # add more if you like
}

with gr.Blocks() as demo:
    gr.Markdown("# Text → Speech (gTTS) — Gradio app")
    with gr.Row():
        with gr.Column(scale=3):
            txt = gr.Textbox(label="Enter text", placeholder="Type something to speak...", lines=6)
            lang = gr.Dropdown(label="Language", choices=list(LANGS.keys()), value="English (US)")
            slow = gr.Checkbox(label="Slow speech (for clarity)", value=False)
            bitrate = gr.Slider(label="Output bitrate (kbps, higher → larger file)", minimum=32, maximum=320, step=32, value=128)
            speak_btn = gr.Button("Generate & Play")
        with gr.Column(scale=2):
            audio_out = gr.Audio(label="Output Audio", type="filepath")
            file_out = gr.File(label="Download MP3")

    # Hook button to function
    speak_btn.click(
        fn=lambda t, l, s, b: text_to_speech(t, LANGS[l], s, int(b)),
        inputs=[txt, lang, slow, bitrate],
        outputs=[audio_out, file_out],
    )

    gr.Markdown("**Notes:** gTTS needs internet access. If you need offline or multi-voice TTS, see notes below.")

if __name__ == "__main__":
    port = int(os.environ.get("PORT",7860))
    demo.launch(share=False,server_port=port,server_name="0.0.0.0")  # set share=True to get a public link
