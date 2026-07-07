# Measuring the Decoupling — data and code for the Implementation-Gap Index

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21230539.svg)](https://doi.org/10.5281/zenodo.21230539)

Reproducibility package for the paper *The Implementation-Gap Index: Measuring the
Decoupling Between AI-Governance Ambition and Enforcement Capacity* (Shoumya Chowdhury,
University of Melbourne).

The Implementation-Gap Index (IGI) measures, for each country, the distance between what its
national AI policy **promises** (ambition) and what its institutions can **enforce** (capacity).
Ambition is scored by expert content-coding of the policy texts; capacity is built from World
Bank governance indicators. This repository holds all the data and code needed to reproduce the
results, tables and figures.

## Headline result
Across 17 countries, six lower- and middle-income states form a **governance-façade** group where
ambition exceeds capacity (Bangladesh, Nigeria, India, Pakistan, Sri Lanka, Kenya). The gap is
significantly negatively correlated with banking depth, regulatory quality, government
effectiveness, income and internet use, and Bangladesh holds the widest gap across 3,000 Monte
Carlo perturbations.

## What's here
```
data/
  structural_data_worldbank.csv   World Bank WDI + WGI panel (20 countries), pulled from the API
  expert_coding_coder1.csv        expert ambition codes, coder 1 (0-3 per dimension)
  expert_coding_coder2.csv        expert ambition codes, coder 2 (independent)
  expert_coding_mean.csv          mean of the two coders (the ambition axis used in the paper)
  nlp_ambition_scores.csv         automated (sentence-embedding) ambition scores, for the NLP test
  igi_results.csv                 final index (ambition, capacity, gap) per country
  policies/                       the 17 official national AI-policy texts (as .txt)
notebooks/
  Implementation_Gap_Index_analysis_v3.ipynb   full pipeline incl. the NLP automation test (Colab)
  ExpertCoding_all17.ipynb                       expert-coding harness (rubric + reader)
  FaceValidity_Coding_v2.ipynb                   strict-rubric coding / validity harness
src/
  build_index.py                  one-command reproduction of the index, stats and figures
figures/                          the paper's figures
```

## Reproduce
```bash
pip install -r requirements.txt
python src/build_index.py
```
This prints the inter-rater reliability (quadratic-weighted Cohen's κ = 0.49; country-level
Spearman = 0.90; 95% of cell scores within one point), the index, the Spearman correlations, and
the Monte Carlo rank stability, and regenerates the four figures. The structural panel is read from
the saved CSV; to re-pull it live from the World Bank API, run the analysis notebook.

## Method in brief
- **Ambition** — each policy is coded 0–3 on six governance dimensions (0 absent, 1 principle, 2
  mechanism, 3 enforceable mechanism), by two independent coders; the final score is their mean.
- **Capacity** — the mean of three World Bank Worldwide Governance Indicators (rule of law,
  government effectiveness, regulatory quality), each 0–100.
- **Gap** = ambition − capacity, aggregated non-compensatively (the weakest link is reported too).
- **NLP test** — two automated text measures are compared with the expert coding; they reproduce it
  only moderately (country-level ρ = 0.63), so automated scoring is a screen, not a substitute.

## Data provenance
World Bank indicators are retrieved from the public World Bank API. The national AI-policy
documents are official government publications, included for reproducibility. Constitutional texts
referenced in the paper are from the Constitute Project and official gazettes.

## Citation
See `CITATION.cff`. Archived on Zenodo: https://doi.org/10.5281/zenodo.21230539

## License
Code and derived data: MIT (see `LICENSE`). Policy documents remain the copyright of their
respective governments.

## Note on AI assistance
AI tools were used for spelling and grammar checking, and to render a hand-drawn conceptual
flowchart into a clean digital figure. The analysis, coding, and substantive text are the author's.
