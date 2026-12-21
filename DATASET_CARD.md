# ThaiVoice-GUIBench

[Manuscript](https://github.com/paphanin/ThaiVoice-GUIBench/releases/download/v1.0.4/ThaiVoice-GUIBench-v1.0.4-corrected.pdf) · [Code and frozen results](https://github.com/paphanin/ThaiVoice-GUIBench/tree/v1.0.4) · [Reproduction package](https://github.com/paphanin/ThaiVoice-GUIBench/releases/tag/v1.0.4)

## Task

Given one synthetic mobile screenshot and one AI-generated spoken command, predict the requested element or one click in original image coordinates. The screen contains several plausible actions. Each example ends after one prediction. All interfaces are mockups, including the finance screens.

The benchmark covers **20 screens, 32 intent–screen mappings, 128 commands and 480 synthetic recordings**. Each of messaging, settings, shopping and mock finance contributes five screens. There are 110 Thai commands and 18 Thai–English commands. All 18 code-switched commands are verbatim.

## Splits and scoring units

| Split | Screens | Commands | WAV files | Included | Excluded |
| --- | ---: | ---: | ---: | ---: | ---: |
| dev | 5 | 32 | 96 | 96 | 0 |
| test | 15 | 96 | 384 | 375 | 9 |
| Total | 20 | 128 | 480 | 471 | 9 |

The splits share no screens. Use dev for tuning. To reproduce the paper, combine both splits and filter to `include_in_experiments == true` for speech conditions. Report test-only results separately. Use one row per `utterance_id` for the gold-text baseline. Keep all renditions of the same command together when estimating uncertainty.

## Instruction design

Each mapping has one command per tier. Generation uses seed 42. Only T1 can use the visible target label. T2 uses intent-specific synonyms or translations, T3 describes the goal, and T4 uses appearance or position. Automated checks reject copied target labels and listed aliases in T2–T4. All screens contain confusable alternatives.

A Thai-speaking author reviewed the 128 commands, edited 20 and removed none. Automated checks and initial rating suggestions cannot establish independent agreement about the target. The benchmark has no human click baseline.

## Data layout

Paths below are relative to the GitHub reproduction package. Read JSONL as UTF-8, one record per literal LF.

| File | Content and joins |
| --- | --- |
| `data/screens/screens.jsonl` | `screen_id`, image path, dimensions and elements. Match `target_element_id` to an element on that screen. |
| `data/intents/intents.jsonl` | Abstract goals keyed by `intent_id`. |
| `data/intents/intent_screen_targets.jsonl` | `mapping_id`, target and distractors for each intent and screen. |
| `data/utterances/utterances_audited.jsonl` | Reference text in `text_gold`, language, tier and target keyed by `utterance_id`. Use this audited file for evaluation. |
| `data/splits/{dev,test}.json` | Screen and utterance assignments. |
| `data/audio/audio_manifest.jsonl` | One row per `audio_id`, linked by `utterance_id`. Includes audio path, split, voice, provider and inclusion flag. |
| `data/audio/audit/tts_exclusion_log.csv` | Review and exclusion history. The manifest flag determines scoring eligibility. |

For spoken evaluation, pass only the screenshot and audio to the system. The paper first transcribes the audio, then gives the screenshot and transcript to the grounder. Never expose reference text, target IDs, boxes, filenames or record identifiers as hints. Filenames can reveal the intent. Use the gold text only for the designated text baseline.

Boxes are `[left, top, right, bottom]` in pixels from the top left. A correct click lies within the image and the target box, including its edges. Parse failures and out-of-image clicks count as errors. Report each tier alongside the overall score.

## Synthetic speech and exclusions

OpenAI marin and cedar and Azure Premwadee cover both splits. Azure Niwat covers test only. Audio is mono PCM at 24 kHz. Nine Azure renditions of T1 code-switched commands were excluded after fidelity review. The 471 scored recordings comprise 111 T1 and 120 each for T2, T3 and T4. No human voices were recorded for this study.

**Duration caveat.** The 256 OpenAI WAVs use streaming length placeholders. Their frozen `duration_ms` values are unreliable. To compute duration, divide the actual PCM byte count by 48,000 (24,000 samples per second × two bytes). Read data in bounded chunks until EOF. Do not allocate a buffer from the declared frame count. The source WAVs and manifest are preserved byte for byte.

## Interpretation and limitations

Synthetic speech does not capture real speakers, dialect diversity, background noise or accessibility needs. Code-switching, tier, voice coverage and exclusions are confounded. Comparisons between independently collected correction runs can reflect run variability. The 140 reviewed cases were purposefully sampled and coded by one unblinded reviewer. Their proportions do not estimate population error rates.

## Attribution and reuse

Paphanin Amnuaikitwanit, Thepchai Supnithi and Nongnuch Ketui (2026). *ThaiVoice-GUIBench: A Controlled Diagnostic Benchmark for Thai and Code-Switched Spoken GUI Grounding*, v1.0.4. [Citation metadata](https://github.com/paphanin/ThaiVoice-GUIBench/blob/v1.0.4/CITATION.cff).

Original benchmark text, annotations and synthetic screens are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original software is MIT licensed. These grants exclude synthesized audio, model outputs, the paper and third-party materials. See the [component license notice](https://github.com/paphanin/ThaiVoice-GUIBench/blob/v1.0.4/LICENSE), [OpenAI terms](https://openai.com/policies/services-agreement/) and [Microsoft terms](https://www.microsoft.com/licensing/terms/productoffering/MicrosoftAzure/EAEAS).
