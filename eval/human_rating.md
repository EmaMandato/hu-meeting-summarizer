# Human quality rating of 5 summaries

## Samples

Use 5 Hungarian recordings of 1–5 minutes each, lecture or meeting style (for example a short public
university lecture clip, a podcast segment, or a meeting recorded with consent). Record each source in
`ratings.csv` (`sample_id`, `source`).

For each sample:

1. Run it through the app.
2. Save the transcript and summary to `eval/samples/<sample_id>.md`.
3. Rate the summary on the four criteria below.

## Rubric (1–5)

| Criterion | 1 | 3 | 5 |
| --- | --- | --- | --- |
| **Faithfulness**: nothing invented or contradicted | Several invented or wrong claims | One minor error | Everything is supported by the audio |
| **Coverage**: main points present | Misses most main points | Misses one main point | All main points covered |
| **Action items**: correct and complete | Wrong or missing | Partly correct | All tasks found, none invented (an empty list is correct if there are none) |
| **Readability**: clear and concise | Hard to follow | Understandable | Clear, well structured |

Overall score = mean of the four criteria.

## Procedure notes

- Rate against the audio (or a reference transcript), not against the Whisper transcript, so ASR errors count.
- If the rater does not speak Hungarian, generate the summary in English and check it against a translated
  reference transcript; state this in the README as a limitation.
- Fill in `ratings.csv`, then run `python eval/aggregate_ratings.py`.
