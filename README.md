---
title: Hungarian Meeting Summarizer
emoji: 🎙️
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
---

# Hungarian lecture & meeting summarizer

AI in Practice – BME MSc 2026 – Homework #44

A web tool that transcribes Hungarian audio with an off-the-shelf Whisper model, then writes a summary and
a list of action items.

- **Live demo:** TODO – Hugging Face Space URL
- **Demo video (optional):** TODO

## How it works

```
audio (upload / microphone)
   → faster-whisper (Whisper "small", language = hu, VAD filter)   transcribe.py
   → transcript
   → LLM via an OpenAI-compatible API, JSON output               summarizer.py
   → summary (3–6 bullets) + action items (task, owner, deadline)
```

- Speech-to-text: [faster-whisper](https://github.com/SYSTRAN/faster-whisper), an optimized
  implementation of OpenAI Whisper. No fine-tuning: the model is used off the shelf.
- Summary: any OpenAI-compatible chat API (OpenAI, Groq, a local server). The prompt asks for JSON, forbids
  invented facts and warns that the transcript may contain recognition errors.
- No speaker diarization (not required).

## Usage

### Web app

Open the Space, upload or record Hungarian audio, choose the summary language (Hungarian or English) and
press **Transcribe and summarize**.

### Run locally

```bash
pip install -r requirements.txt
export LLM_API_KEY=...                       # your API key
export LLM_BASE_URL=https://api.groq.com/openai/v1   # or another OpenAI-compatible endpoint
export LLM_MODEL=llama-3.3-70b-versatile     # a model served by that endpoint
export WHISPER_MODEL=small                   # tiny | base | small | medium | large-v3
python app.py
```

### Deploy on Hugging Face Spaces

1. Create a new Space (SDK: Gradio, free CPU) and push this repository to it.
2. In *Settings → Variables and secrets* add `LLM_API_KEY` (secret), `LLM_BASE_URL` and `LLM_MODEL`.

## Evaluation

### 1. Word error rate on 100 utterances (Google FLEURS, Hungarian)

- Data: first 100 utterances of the `hu_hu` **test** split of
  [google/fleurs](https://huggingface.co/datasets/google/fleurs).
- Normalization (applied to reference and hypothesis): Unicode NFC, lowercase, punctuation removed,
  whitespace collapsed. Hungarian accented letters are kept.
- Metric: corpus WER = (substitutions + deletions + insertions) / reference words, plus CER.
- Uncertainty: 95% confidence interval from 10,000 bootstrap resamples of the 100 utterances.
- Run: `python eval/wer_fleurs.py --model small --n 100`, or open `eval/run_wer_colab.ipynb` in Colab (GPU).

| Model | WER | 95% CI | CER | Sub / Del / Ins |
| --- | --- | --- | --- | --- |
| Whisper small | TODO | TODO | TODO | TODO |

Per-utterance results: `results/wer_small.csv`.

### 2. Human quality rating of 5 summaries

Rubric and procedure: [`eval/human_rating.md`](eval/human_rating.md). Four criteria rated 1–5:
faithfulness, coverage, action items, readability. Raw scores: `eval/ratings.csv`; aggregate with
`python eval/aggregate_ratings.py`.

| | Faithfulness | Coverage | Action items | Readability | Overall |
| --- | --- | --- | --- | --- | --- |
| Mean (n = 5) | TODO | TODO | TODO | TODO | TODO |

## Experiences and lessons learned

TODO – write in your own words. Points to cover:

- **Tools used:** e.g. Claude (planning, code generation, evaluation design); list any others you used.
- **Key prompts:** e.g. the request that produced the project skeleton, and the summarization system prompt
  in `summarizer.py`.
- **What had to be fixed by hand:** e.g. dataset loading version, deployment settings, prompt changes after
  looking at real outputs.
- **What the numbers show:** where Whisper fails on Hungarian (long agglutinative words, names, numbers),
  and how those errors affect the summaries.
- **Limitations:** 100 short read-speech utterances are not meeting audio; 5 ratings by one rater are a
  small sample; state whether the rater speaks Hungarian.

## Repository structure

```
app.py                     Gradio UI
transcribe.py              Whisper transcription (faster-whisper)
summarizer.py              LLM summary + action items
eval/wer_fleurs.py         WER on FLEURS with bootstrap CI
eval/run_wer_colab.ipynb   one-click Colab run of the WER evaluation
eval/human_rating.md       rating rubric and procedure
eval/ratings.csv           human scores (5 summaries)
eval/aggregate_ratings.py  rating summary table
results/                   evaluation outputs
```
