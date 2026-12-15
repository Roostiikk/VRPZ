"""Netflix dataset analyzer using built-in Python (split(','), comprehensions, generators, iterators)."""

import os
from typing import Dict, Generator, Iterator, List, Optional, Tuple


SERIES_AND_MOVIE_TYPES = {"movie", "tvMovie", "tvSeries", "tvMiniSeries"}


def _split_csv_line_with_quotes(record_line: str) -> List[str]:
    """Parse one CSV record using str.split(',') while preserving quoted commas."""
    raw_tokens = record_line.split(",")
    fields: List[str] = []
    buffer: List[str] = []
    in_quotes = False

    for token in raw_tokens:
        if not in_quotes:
            quote_count = token.count('"')
            if quote_count % 2 == 1:
                in_quotes = True
                buffer = [token]
            else:
                fields.append(_unquote(token))
        else:
            buffer.append(token)
            if token.count('"') % 2 == 1:
                in_quotes = False
                fields.append(_unquote(",".join(buffer)))
                buffer = []

    if buffer:
        fields.append(_unquote(",".join(buffer)))
    return fields


def _unquote(value: str) -> str:
    stripped = value.strip("\r\n")
    if len(stripped) >= 2 and stripped.startswith('"') and stripped.endswith('"'):
        return stripped[1:-1].replace('""', '"')
    return stripped


def load_netflix_csv(filepath: str) -> Tuple[List[str], List[List[str]]]:
    """Load CSV via built-in file I/O and split(',') into a list of lists."""
    logical_records: List[str] = []
    pending_lines: List[str] = []
    open_quotes = 0

    with open(filepath, "r", encoding="utf-8") as handle:
        for physical_line in handle:
            clean_line = physical_line.rstrip("\r\n")
            pending_lines.append(clean_line)
            open_quotes += clean_line.count('"')
            if open_quotes % 2 == 0:
                logical_records.append("\n".join(pending_lines))
                pending_lines = []
                open_quotes = 0

    if pending_lines:
        logical_records.append("\n".join(pending_lines))

    parsed_rows = [_split_csv_line_with_quotes(rec) for rec in logical_records if rec]
    header = parsed_rows[0]
    data_rows = parsed_rows[1:]
    return header, data_rows


def _to_float(raw: str) -> Optional[float]:
    val = raw.strip()
    if not val or val == r"\N":
        return None
    try:
        return float(val)
    except ValueError:
        return None


def _to_int(raw: str) -> Optional[int]:
    val = raw.strip()
    if not val or val == r"\N":
        return None
    try:
        return int(float(val))
    except ValueError:
        return None


def filter_high_rated_first_five(
    rows: List[List[str]], col_idx: Dict[str, int], min_rating: float = 7.5
) -> List[List[str]]:
    """Task 2: Comprehension returning first 5 columns where rating > 7.5."""
    rating_pos = col_idx["rating"]
    return [
        row[:5]
        for row in rows
        if (_to_float(row[rating_pos]) or -1.0) > min_rating
    ]


def iter_english_after_year(
    rows: List[List[str]], col_idx: Dict[str, int], after_year: int = 2015
) -> Generator[List[str], None, None]:
    """Task 3: Generator yielding English movies/series whose endYear > 2015."""
    lang_pos = col_idx["language"]
    type_pos = col_idx["type"]
    end_pos = col_idx["endYear"]

    for row in rows:
        end_year = _to_int(row[end_pos])
        if (
            row[lang_pos].strip() == "English"
            and row[type_pos].strip() in SERIES_AND_MOVIE_TYPES
            and end_year is not None
            and end_year > after_year
        ):
            yield row


class LongCastIterator:
    """Task 4: Custom iterator returning cast strings longer than min_length characters."""

    def __init__(self, rows: List[List[str]], cast_index: int, min_length: int = 50) -> None:
        self._rows = rows
        self._cast_index = cast_index
        self._min_length = min_length
        self._cursor = 0

    def __iter__(self) -> Iterator[str]:
        return self

    def __next__(self) -> str:
        while self._cursor < len(self._rows):
            cast_text = self._rows[self._cursor][self._cast_index].strip()
            self._cursor += 1
            if len(cast_text) > self._min_length:
                return cast_text
        raise StopIteration


def compute_adult_and_popular_stats(
    rows: List[List[str]], col_idx: Dict[str, int], min_votes: int = 1000
) -> Tuple[int, float]:
    """Task 5: Count isAdult == 1 entries and mean rating where numVotes > 1000."""
    adult_pos = col_idx["isAdult"]
    votes_pos = col_idx["numVotes"]
    rating_pos = col_idx["rating"]

    adult_count = 0
    popular_ratings: List[float] = []

    for row in rows:
        if _to_int(row[adult_pos]) == 1:
            adult_count += 1
        votes = _to_int(row[votes_pos])
        rating = _to_float(row[rating_pos])
        if votes is not None and votes > min_votes and rating is not None:
            popular_ratings.append(rating)

    avg_popular = sum(popular_ratings) / len(popular_ratings) if popular_ratings else 0.0
    return adult_count, avg_popular


def _iter_valid_ratings(rows: List[List[str]], rating_pos: int) -> Generator[float, None, None]:
    for row in rows:
        val = _to_float(row[rating_pos])
        if val is not None:
            yield val


def _iter_shows_with_episodes(
    rows: List[List[str]], col_idx: Dict[str, int], min_episodes: int
) -> Generator[Tuple[str, float], None, None]:
    title_pos = col_idx["title"]
    ep_pos = col_idx["episodes"]
    rating_pos = col_idx["rating"]

    for row in rows:
        episodes = _to_int(row[ep_pos])
        rating = _to_float(row[rating_pos])
        if episodes is not None and episodes > min_episodes and rating is not None:
            yield row[title_pos].strip(), rating


def find_above_avg_multi_episode_titles(
    rows: List[List[str]], col_idx: Dict[str, int], min_episodes: int = 10
) -> Tuple[float, List[str]]:
    """Task 6: Generator + comprehension for titles with >10 episodes and above-average rating."""
    all_ratings = [r for r in _iter_valid_ratings(rows, col_idx["rating"])]
    mean_rating = sum(all_ratings) / len(all_ratings) if all_ratings else 0.0
    titles = [
        title
        for title, rating in _iter_shows_with_episodes(rows, col_idx, min_episodes)
        if rating > mean_rating
    ]
    return mean_rating, titles


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "netflix_list.csv")

    header, rows = load_netflix_csv(csv_path)
    col_idx = {name: idx for idx, name in enumerate(header)}

    print(f"1. Завантажено записів: {len(rows)} | Колонок у заголовку: {len(header)}")

    high_rated = filter_high_rated_first_five(rows, col_idx, min_rating=7.5)
    print(f"2. Шоу/фільмів із рейтингом > 7.5 (перші 5 колонок): {len(high_rated)}")
    for sample in high_rated[:5]:
        print("  ", sample)

    eng_after_2015 = list(iter_english_after_year(rows, col_idx, after_year=2015))
    print(f"3. Англомовних шоу/фільмів із endYear > 2015: {len(eng_after_2015)}")
    for sample in eng_after_2015[:5]:
        print(f"   {sample[col_idx['title']]} ({sample[col_idx['type']]}, {sample[col_idx['endYear']]})")

    print("4. Перші 10 записів поля cast довжиною > 50 символів:")
    cast_iter = LongCastIterator(rows, col_idx["cast"], min_length=50)
    for idx in range(10):
        try:
            cast_val = next(cast_iter)
            preview = cast_val[:90] + "..." if len(cast_val) > 90 else cast_val
            print(f"   [{idx + 1}] (len={len(cast_val)}) {preview}")
        except StopIteration:
            break

    adult_cnt, avg_pop_rating = compute_adult_and_popular_stats(rows, col_idx, min_votes=1000)
    print(
        f"5. Кількість записів для дорослих (isAdult == 1): {adult_cnt} | "
        f"Середній рейтинг (numVotes > 1000): {avg_pop_rating:.4f}"
    )

    mean_rating, top_titles = find_above_avg_multi_episode_titles(rows, col_idx, min_episodes=10)
    print(
        f"6. Середній рейтинг по датасету: {mean_rating:.4f} | "
        f"Шоу з > 10 епізодів та рейтингом вище середнього: {len(top_titles)}"
    )
    print("   Перші 10 заголовків:", top_titles[:10])


if __name__ == "__main__":
    main()
