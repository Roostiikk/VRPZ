# Лабораторна робота №4 — Завантаження, аналіз і фільтрація біомедичних сигналів ЕКГ

## Склад проєкту
- `data/adfecgdb/` — датасет PhysioNet *Abdominal and Direct Fetal ECG Database 1.0.0*.
- `ecg_processor.py` — модуль читання `.edf`, завантаження в PostgreSQL (`adfed`), передобробки в `pandas`, пошуку R-піків у `NumPy`/`SciPy` та фільтрації фільтром Баттерворта (перевірено `flake8`).
- `fetal_ecg_analysis.ipynb` — виконаний Jupyter Notebook з усіма результатами та графіками.
- `plots/` — збережені графіки PNG.
