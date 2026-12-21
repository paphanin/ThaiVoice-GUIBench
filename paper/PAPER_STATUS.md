# Manuscript notes

The [corrected v1.0.4 archive](https://github.com/paphanin/ThaiVoice-GUIBench/releases/download/v1.0.4/ThaiVoice-GUIBench-v1.0.4-corrected.zip) contains the November 4 submission PDF and its LaTeX source. Paphanin Amnuaikitwanit and Nongnuch Ketui are the corresponding authors. The final PDF was exported from Word after conversion from LaTeX. Compiling the TeX source produces a six-page version with different typesetting. The paper cites v1.0.3 for the unchanged experimental data. See [the reproduction guide](../docs/REPRODUCIBILITY.md) for build instructions and [the release history](../CHANGELOG.md) for version differences.

## Revised interpretation

- Correction differences are exploratory associations from independent runs, not causal estimates. GPT-5.5/Typhoon/C has WC=0/CW=6 from three commands, unadjusted post-hoc p=0.03125, with repeated-rendition and multiple-comparison caveats. No significance claim remains in the abstract or conclusion.
- No detectable gold-versus-ASR difference does not establish equivalence, robustness, adequate power, or a model ceiling. All six baseline rows include T1--T4 scores; GPT-5.5 gold T4 is 62.50 percent, versus 58.33--59.17 percent under raw ASR.
- One Thai-speaking author reviewed all 128 commands, with 20 edits. Human checks are separated from heuristic score prefilling and leakage validation. No independent human reference clicks/agreement by tier are available.
- One unblinded reviewer coded 140 purposively selected cases. No inter-reviewer agreement, between-reviewer dispute resolution, or benchmark-wide ambiguity prevalence is claimed.
- T1-only code-switching appears in the abstract and conclusion. Cosmetic changes and literal/normalized metrics are distinguished; transliteration equivalence remains unverified.
- Provider weighting, native-probe selection/subgroup counts, exact prompts, and historical serving gaps are disclosed. The selected native probe does not establish fairness.
