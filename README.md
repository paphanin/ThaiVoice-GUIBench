# ThaiVoice-GUIBench

**A Controlled Diagnostic Benchmark for Thai and Code-Switched Spoken GUI Grounding**

Paphanin Amnuaikitwanit<sup>*</sup> · Thepchai Supnithi · Nongnuch Ketui<sup>*</sup><br>
<sup>*</sup> Corresponding authors

[Paper (PDF)](paper/main.pdf) · [Hugging Face dataset](https://huggingface.co/datasets/Paphanin/ThaiVoice-GUIBench) · [Download corrected v1.0.4](https://github.com/paphanin/ThaiVoice-GUIBench/releases/download/v1.0.4/ThaiVoice-GUIBench-v1.0.4-corrected.zip) · [Dataset card](DATASET_CARD.md) · [Reproduction guide](docs/REPRODUCIBILITY.md) · [Citation](CITATION.cff)

How does the way a speaker describes a button affect where a model clicks? ThaiVoice-GUIBench holds the screen and target fixed while varying the command from a direct label to a visual description. Each trial pairs one synthetic screenshot with one spoken command and asks for a single click.

The benchmark contains **20 synthetic screens, 128 commands and 471 scored recordings**. All speech is AI-generated. The four domains are messaging, settings, shopping and mock finance.

## One target, four ways to ask

<table>
<tr><td rowspan="5" width="32%" align="center">
<img src="data/screens/images/messaging_001.png" width="235" alt="Synthetic Thai messaging screen with the archive action in the center list">
</td><th align="left">Instruction</th><th align="left">Audited Thai command · synthetic audio</th></tr>
<tr><td><strong>T1</strong><br>Verbatim</td><td>ช่วยแตะ เก็บถาวร สำหรับซ่อนบทสนทนาให้หน่อย<br><a href="data/audio/wav/openai/voice_01/dev__map_archive_chat_001_t1_verbatim_01.wav">Listen to T1</a></td></tr>
<tr><td><strong>T2</strong><br>Paraphrase</td><td>ย้ายแชตนี้ออกจากหน้าหลักให้หน่อย<br><a href="data/audio/wav/openai/voice_01/dev__map_archive_chat_001_t2_paraphrase_01.wav">Listen to T2</a></td></tr>
<tr><td><strong>T3</strong><br>Intent</td><td>จะเอาห้องนี้ออกจากรายการหลัก ต้องกดตรงไหน<br><a href="data/audio/wav/openai/voice_01/dev__map_archive_chat_001_t3_intent_01.wav">Listen to T3</a></td></tr>
<tr><td><strong>T4</strong><br>Visual or positional</td><td>ขอเลือกส่วนที่เป็นรายการกลางหน้าจอในหน้าแชตให้หน่อย<br><a href="data/audio/wav/openai/voice_01/dev__map_archive_chat_001_t4_visual_positional_01.wav">Listen to T4</a></td></tr>
</table>

All four commands refer to **เก็บถาวร** (archive). T1 names the action. T2 and T3 draw on the underlying intent, while T4 uses the screen layout. T2–T4 are generated without the target label and checked for copied labels and aliases. Every screen contains confusable alternatives.

## Baseline click accuracy

A correct prediction lands inside the target box. Percentages include parsing failures and out-of-bounds clicks as errors. Gold uses the reference text once per command. Whisper and Typhoon use transcripts of each included recording.

| Grounder | Transcript | n | T1 | T2 | T3 | T4 | Overall |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GPT-5.5 | Gold | 128 | 100.00 | 71.88 | 71.88 | 62.50 | 76.56 |
| GPT-5.5 | Whisper | 471 | 100.00 | 73.33 | 72.50 | 59.17 | 75.80 |
| GPT-5.5 | Typhoon | 471 | 100.00 | 75.83 | 73.33 | 58.33 | 76.43 |
| UI-TARS | Gold | 128 | 75.00 | 34.38 | 43.75 | 25.00 | 44.53 |
| UI-TARS | Whisper | 471 | 70.27 | 29.17 | 29.17 | 30.00 | 39.07 |
| UI-TARS | Typhoon | 471 | 56.76 | 41.67 | 40.83 | 23.33 | 40.34 |

[Source results](data/results/table3_grounding_degradation.csv) · [Evaluation protocol](docs/REPRODUCIBILITY.md)

Both models scored highest on T1 in every transcript condition. The 18 Thai–English commands all belong to T1, so these results cannot isolate a code-switching effect. The small gold-to-ASR differences for GPT-5.5 do not establish equivalence. Transcript correction comparisons are exploratory because repeated runs sometimes changed click outcomes even with identical prompts.

## Use the dataset

The [Hugging Face mirror](https://huggingface.co/datasets/Paphanin/ThaiVoice-GUIBench/tree/v1.0.4) embeds the audio, screen and target box in each row. Install `datasets` and run the following to count scored trials without decoding media.

```python
from datasets import load_dataset

trials = load_dataset("Paphanin/ThaiVoice-GUIBench", revision="v1.0.4")
for split, rows in trials.items():
    print(split, sum(rows["include_in_experiments"]))  # dev 96, test 375
```

For spoken evaluation, provide only the audio and screenshot to the system. Keep reference text, file paths, IDs and boxes out of model inputs. The paper pools both splits. Of 480 recordings, nine remain available for audit and are excluded from scoring. See the [dataset card](DATASET_CARD.md) for split policy, voice coverage and the WAV duration caveat.

## Reproduce the paper

Download and extract the [checksummed release](https://github.com/paphanin/ThaiVoice-GUIBench/releases/tag/v1.0.4). From its root, use Python 3.12 or newer to validate the data and recompute click scores from saved predictions. Once dependencies are installed, these commands run offline without model credentials.

```sh
python -m pip install -r requirements-validation.txt
python -m pytest -q
python scripts/validate_audio_manifest.py
python scripts/evaluate_grounding.py --output-dir tmp/recomputed_grounding
```

The [reproduction guide](docs/REPRODUCIBILITY.md) lists all ten validation checks, [prompts](docs/prompts), historical configuration limits and manuscript build steps. The [v1.0.3 release cited in the paper](https://github.com/paphanin/ThaiVoice-GUIBench/releases/tag/v1.0.3) preserves the experimental record. [v1.0.4](CHANGELOG.md) updates the manuscript and documentation with the same data and predictions.

## Citation and reuse

P. Amnuaikitwanit, T. Supnithi and N. Ketui (2026). *ThaiVoice-GUIBench: A Controlled Diagnostic Benchmark for Thai and Code-Switched Spoken GUI Grounding*. Version 1.0.4. [Machine-readable citation](CITATION.cff).

The original code uses the [MIT license](LICENSE-MIT). Original benchmark text, annotations and synthetic screens use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE) for exclusions covering the paper, synthetic audio, model outputs and third-party materials.
