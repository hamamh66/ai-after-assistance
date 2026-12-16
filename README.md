# What remains after AI assistance?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25305787.svg)](https://doi.org/10.5281/zenodo.25305787)

Reproducible analysis for the article *What remains after AI assistance? Sharp bounds on uncertainty in tutor and advice comparisons* (H. Hamam).

The code regenerates every figure, table and number of the article from aggregate estimates transcribed from published studies. It answers two questions that arise when only summary statistics are available:

1. **Tutor comparisons.** When two interfaces are compared during assisted practice and on an unaided examination against a shared control, which conclusions hold whatever the unreported covariance of the coefficients? The code computes a simultaneous lower bound over all weightings of practice and examination, the weight on practice beyond which one interface is preferred, and the effect of rounding in the published table.
2. **Repeated advice decisions.** When a study reports only how many correct answers were accepted and how many incorrect answers were rejected, how small or large can the participant-based standard error of a decision score be? The code finds both endpoints exactly, constructs response tables that attain them, and checks the algorithm against exhaustive enumeration.

No participant-level records are included or required.

## Contents

| Path | Content |
|---|---|
| `Code/AI_After_Assistance.ipynb` | Main notebook (Colab-ready). Sections 0–11; section 11 checks every value printed in the article |
| `Code/after_assistance.py` | Script version of the notebook |
| `Code/bounds.py` | Standalone computation of the sharp variance bounds and tutor thresholds (standard library only) |
| `Code/check_release.py` | Independent check of the exported allocation tables (standard library only) |
| `Code/framework.py`, `Code/plot_bounds.py` | Vector drawings of Figs. 1 and 8 |
| `Data/` | Transcribed inputs (`math`, `advice`, `social`, `audit`) and derived tables |
| `Derived/` | `bounds.csv` (standard-error endpoints on a 101-point grid), `witnesses.csv` (constructed response tables attaining them), `tutor.json` (weight thresholds) |
| `Figures/` | The eight figures as vector PDF |

## Reproduce

**Colab or Jupyter.** Open `Code/AI_After_Assistance.ipynb` and run all cells (about 10 s on a CPU). In Colab, small result files are copied to `MyDrive/Outputs/AI_After_Assistance/`.

**Command line** (Python 3.10 or later):

    pip install -r requirements.txt
    python3 Code/bounds.py          # regenerates Derived/
    python3 Code/check_release.py   # independent verification
    python3 Code/after_assistance.py

The two first scripts need only the Python standard library. Run without the `-O` flag, since the checks use assertions. Expected final line of the notebook or script: `35 of 35 checks passed`.

## Data sources

| File | Source |
|---|---|
| `Data/math.csv` | Bastani et al. (2025), *PNAS*, doi:10.1073/pnas.2422633122, Table 1 (coefficients and standard errors × 100) |
| `Data/advice.csv` | Xing et al. (2026), *Scientific Reports*, doi:10.1038/s41598-026-80733-5, Fig. 3 and reported design (200 participants, 12 items per answer type) |
| `Data/social.csv` | Li et al. (2026), *Journal of Experimental Social Psychology*, doi:10.1016/j.jesp.2026.104911, Table 1 |
| `Data/audit.csv` | Report-level coding of nine published studies, with locators |

The original authors retain all rights to their studies. Rates in `Data/advice.csv` are the integer percentages displayed in the source and are treated as exact totals in the constructed examples.

### Optional participant-level check

Section 7 of the notebook can reanalyse the advice experiment from the authors' archived trial-level data (doi:10.5281/zenodo.21930691). Download the file yourself, place it in `Datasets/Xing_2026_AI_Cues/` (in Colab, `MyDrive/Datasets/Xing_2026_AI_Cues/`), set `AFTER_TRIAL_FILE` to its name and map the four column names in Section 7 after checking the codebook. The section is skipped when no file is present. Never commit participant records to this repository.

## Scope

Intervals use normal approximations conditional on the items. Constructed response tables establish that a bound is attainable; they are not observations. Error frequencies other than the administered 50 % are reweighting scenarios that hold behaviour fixed.

## Citation

Hamam, H. (2026). *What remains after AI assistance? Reproducible analysis of weighted tutor comparisons and sharp participant-allocation bounds* (v1.0.0). Zenodo. https://doi.org/10.5281/zenodo.25305787

See also `CITATION.cff`. Please also cite the original empirical studies above.

## Licence

MIT. See `LICENSE`.
