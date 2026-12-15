# Лабораторна робота №2 — Аналіз датасету Netflix засобами Python

## Склад проєкту
- `data/netflix_list.csv` — датасет `snehaanbhawal/netflix-tv-shows-and-movie-list` із Kaggle (7008 записів).
- `netflix_analyzer.py` — реалізація всіх 6 операцій (вбудований CSV-парсинг через `split(',')`, спискові включення, генератор із `yield`, власний клас-ітератор `LongCastIterator`, обчислення статистики, комбінація генератора та включень).
- `tests/test_netflix_analyzer.py` — модульні тести (`pytest`).

## Запуск
```powershell
C:\VRPZ\lab2\.venv\Scripts\python.exe C:\VRPZ\lab2\netflix_analyzer.py
C:\VRPZ\lab2\.venv\Scripts\python.exe -m pytest C:\VRPZ\lab2\tests
```
