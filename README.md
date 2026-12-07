---
title: Hungarian Meeting Summarizer
emoji: 🎙️
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 5.50.0
app_file: app.py
pinned: false
---

# Hungarian lecture & meeting summarizer

AI in Practice – BME MSc 2026 – Homework #44

A web tool that transcribes Hungarian audio with an off-the-shelf Whisper model, then writes a summary and
a list of action items (concrete tasks: who does what, by when).

- **Live demo:** - https://huggingface.co/spaces/ManuMandy/hu-meeting-summarizer
- **Repository:** https://github.com/EmaMandato/hu-meeting-summarizer

## How it works

```
audio (upload / microphone)
   → Whisper large-v3, language = hu                               transcribe.py
   → transcript
   → gpt-oss-120b (Groq, OpenAI-compatible API), JSON output       summarizer.py
   → summary (3–6 bullets) + action items (task, owner, deadline)
```

- **Speech-to-text:** off-the-shelf OpenAI Whisper, no fine-tuning. Locally and in the evaluation it runs with
  [faster-whisper](https://github.com/SYSTRAN/faster-whisper) on the GPU. On the public Space, which has no GPU,
  the same Whisper large-v3 runs through Groq's API (`WHISPER_BACKEND=groq`).
- **Summary:** any OpenAI-compatible chat API; we use `openai/gpt-oss-120b` on Groq. The prompt asks for JSON,
  forbids invented facts and warns that the transcript may contain recognition errors.
- No speaker diarization (not required).

## Usage

### Web app

Open the Space, upload or record Hungarian audio, choose the summary language (Hungarian or English) and press
**Transcribe and summarize**.

### Run locally

```bash
pip install -r requirements.txt
export LLM_API_KEY=...                                # Groq API key
export LLM_BASE_URL=https://api.groq.com/openai/v1
export LLM_MODEL=openai/gpt-oss-120b
export WHISPER_MODEL=large-v3                         # tiny | base | small | medium | large-v3
python app.py                                         # http://127.0.0.1:7860
```

On Windows PowerShell use `$env:LLM_API_KEY="..."` instead of `export`. GPU use needs the CUDA 12 cuBLAS and
cuDNN 9 libraries (see the faster-whisper README); without them it runs on the CPU.

### Deploy on Hugging Face Spaces

1. Create a Space (SDK: Gradio, free ZeroGPU tier) and upload this repository.
2. In *Settings → Variables and secrets* add `LLM_API_KEY` (secret), `LLM_BASE_URL`, `LLM_MODEL` and
   `WHISPER_BACKEND=groq`.

## Evaluation

### 1. Word error rate on 100 utterances (Google FLEURS, Hungarian)

- **Data:** first 100 utterances of the `hu_hu` **test** split of
  [google/fleurs](https://huggingface.co/datasets/google/fleurs) (read speech, 16 kHz).
- **Models:** off-the-shelf Whisper `small` and `large-v3` via faster-whisper (float16, RTX 4060), language forced to Hungarian.
- **Normalization** (reference and hypothesis): Unicode NFC, lowercase, punctuation removed, whitespace collapsed; Hungarian accented letters kept.
- **Metrics:** corpus WER = (substitutions + deletions + insertions) / reference words, and CER.
- **Uncertainty:** 95% confidence interval from 10,000 bootstrap resamples of the utterances. The model comparison uses a paired bootstrap on the same utterances.
- **Run:** `python eval/wer_fleurs.py --model small` and `--model large-v3`, then `python eval/report_wer.py`.

| Model | WER | 95% CI | CER | Sub / Del / Ins | Time (100 utt.) |
| --- | --- | --- | --- | --- | --- |
| Whisper small | 38.5% | 35.1–41.9% | 10.5% | 611 / 62 / 81 | 80 s |
| Whisper large-v3 | 13.8% | 11.9–15.7% | 4.2% | 213 / 13 / 44 | 261 s |

**Paired comparison:** large-v3 reduces WER by 24.7 points (95% paired bootstrap CI 21.7–27.7). It is better on
94 of 100 utterances, worse on 2 and equal on 4.

**Interpretation:**
- The larger model is about 3× more accurate and about 3× slower; the confidence intervals do not overlap, so the gain is not a sampling effect.
- For both models WER is about 3–4× CER and most errors are substitutions. Hungarian is agglutinative: one wrong suffix makes the whole word count as an error, so WER penalizes Hungarian more than the character-level errors suggest.
- FLEURS is clean read speech; real lectures and meetings (spontaneous speech, noise, proper names) will have a higher WER.

Full report with per-utterance distribution and the hardest examples: [`results/wer_report.md`](results/wer_report.md).
Per-utterance data: `results/wer_small.csv`, `results/wer_large-v3.csv`.

### 2. Human quality rating of 5 summaries

- **Samples:** 5 public Hungarian recordings of 1–3 minutes (talks, lectures and a TV debate), processed with
  `python eval/run_samples.py` (Whisper large-v3 + gpt-oss-120b).
- **Raters:** two native Hungarian speakers (A, B), independently, on the rubric in
  [`eval/human_rating.md`](eval/human_rating.md): faithfulness, coverage, action items, readability, each 1–5.
  Rater B did not score action items, so that column uses rater A only.

| | Faithfulness | Coverage | Action items | Readability | Overall |
| --- | --- | --- | --- | --- | --- |
| Mean (2 raters, n = 5) | 4.7 | 4.3 | 4.6 (A only) | 4.5 | 4.5 |

- **Inter-rater agreement** (15 score pairs): 53% exact, 87% within ±1 point, mean absolute difference 0.57.
- **Weakest sample – s5** (overall 3.8), a TV debate. Whisper wrote the writer *Madách* as "madács", so the summary
  called the references "unclear" and missed the speaker's main argument. The figurative "let me pass you the ball,
  Zsolt" (i.e. handing over the word) was extracted as an action item. Both errors are visible in the scores.
- Rater comments: "overall working fine, everything was understandable"; "some language problems" in s2.
- **Limitations:** 5 samples and 2 raters show failure patterns, not a precise quality estimate.

Per-sample scores and comments: [`results/human_rating.md`](results/human_rating.md); raw scores: [`eval/ratings.csv`](eval/ratings.csv).

## Experiences and lessons learned

**Tools.** I used Claude (Anthropic) as a coding and planning assistant: project structure, the Gradio app, the
evaluation scripts and debugging. Key prompts were a description of the assignment with "keep it simple, I have
little time", and follow-ups with the exact error messages from my terminal. The summarization prompt is in
`summarizer.py`.

**What had to be fixed by hand or with extra debugging:**
- **Dependency break:** PyAV 19 removed an argument that faster-whisper still uses, so decoding any mp3/wav failed.
  Fixed by pinning `av<19`. The WER script was not affected because FLEURS audio is already decoded.
- **Duplicate ids in FLEURS:** the same sentence is read by several speakers and shares one id, so the first
  version of the comparison script aligned rows wrongly. Fixed by aligning by row position.
- **Environment:** Python 3.14 was too new for some packages (used 3.12); the GPU needed the CUDA 12 cuBLAS and
  cuDNN 9 libraries on Windows; the LLM originally planned was no longer offered by the provider, so I switched to
  `gpt-oss-120b`.
- **Deployment:** a free Space has no GPU, so Whisper large-v3 would be too slow there; it runs through Groq's API
  instead, with the same model that was evaluated.

**What the numbers taught me.**
- Model size matters a lot for Hungarian: small → large-v3 cut WER from 38.5% to 13.8%.
- WER is a harsh metric for an agglutinative language; CER tells a more complete story.
- ASR errors propagate: one misspelled proper name was enough for the LLM to miss the main point of a summary.
- The LLM can take figurative language literally when extracting action items.
- Since I do not speak Hungarian, the human rating had to be done by native speakers; an LLM judge would not satisfy a "human" evaluation.

**Possible improvements:** pass expected names and terms to Whisper as an `initial_prompt`; evaluate on
spontaneous meeting speech; add speaker diarization so action items get correct owners.

## Repository structure

```
app.py                     Gradio UI
transcribe.py              Whisper transcription (faster-whisper locally, or Groq API)
summarizer.py              LLM summary + action items
eval/wer_fleurs.py         WER on FLEURS with bootstrap CI
eval/report_wer.py         readable WER report + paired model comparison
eval/run_wer_colab.ipynb   optional Colab run of the WER evaluation
eval/run_samples.py        transcribe + summarize all audio files in eval/samples
eval/human_rating.md       rating rubric and procedure
eval/ratings.csv           human scores (2 raters × 5 summaries)
eval/aggregate_ratings.py  rating summary and inter-rater agreement
results/                   evaluation outputs
```
