"""Gradio web app: Hungarian audio -> Whisper transcript -> summary + action items."""
from __future__ import annotations

import gradio as gr

from summarizer import summarize, to_markdown
from transcribe import BACKEND, DEFAULT_MODEL, transcribe

ASR_LABEL = "whisper-large-v3 via Groq API" if BACKEND == "groq" else f"{DEFAULT_MODEL}, faster-whisper"

# Hugging Face ZeroGPU Spaces expect at least one @spaces.GPU function at startup.
# Transcription runs on Groq there, so this is only a placeholder; locally `spaces` is absent and this is skipped.
try:
    import spaces

    @spaces.GPU(duration=5)
    def _zerogpu_placeholder():
        return True
except ImportError:
    pass


def run(audio_path: str | None, output_language: str):
    if not audio_path:
        raise gr.Error("Upload or record an audio file first.")
    transcript = transcribe(audio_path, DEFAULT_MODEL)
    if not transcript:
        return "", "_No speech detected._", ""
    try:
        summary_md, actions_md = to_markdown(summarize(transcript, output_language))
    except Exception as exc:  # show transcript even if the LLM call fails
        summary_md, actions_md = f"**Summary failed:** {exc}", ""
    return transcript, summary_md, actions_md


with gr.Blocks(title="Hungarian lecture & meeting summarizer") as demo:
    gr.Markdown(
        "# Hungarian lecture & meeting summarizer\n"
        f"Transcribes Hungarian audio with Whisper (`{ASR_LABEL}`), "
        "then writes a summary and action items with an LLM."
    )
    with gr.Row():
        with gr.Column():
            audio = gr.Audio(sources=["upload", "microphone"], type="filepath", label="Hungarian audio")
            language = gr.Radio(["Hungarian", "English"], value="Hungarian", label="Summary language")
            button = gr.Button("Transcribe and summarize", variant="primary")
        with gr.Column():
            summary = gr.Markdown(label="Summary")
            actions = gr.Markdown(label="Action items")
    transcript = gr.Textbox(label="Transcript", lines=10)
    button.click(run, inputs=[audio, language], outputs=[transcript, summary, actions])

if __name__ == "__main__":
    demo.launch()
