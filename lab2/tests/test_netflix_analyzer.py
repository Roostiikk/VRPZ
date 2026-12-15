"""Unit tests for Lab 2 Netflix CSV analyzer."""

from pathlib import Path

from netflix_analyzer import (
    LongCastIterator,
    compute_adult_and_popular_stats,
    filter_high_rated_first_five,
    find_above_avg_multi_episode_titles,
    iter_english_after_year,
    load_netflix_csv,
)

SAMPLE_CSV = """imdb_id,title,popular_rank,certificate,startYear,endYear,episodes,runtime,type,orign_country,language,plot,summary,rating,numVotes,genres,isAdult,cast,image_url
tt1,"Alpha, Show",1,16,2015,2020,24,45,tvSeries,USA,English,"Line 1, part","Full text",8.2,5000,"Drama,Sci-Fi",0,"['Actor One', 'Actor Two', 'Actor Three', 'Actor Four', 'Actor Five']",https://x/1.jpg
tt2,Beta Movie,2,12,2014,, ,110,movie,USA,English,Simple,Summary,6.0,500,Action,0,"['Short']",https://x/2.jpg
tt3,Gamma Series,3,18,2010,2014,15,50,tvSeries,Spain,Spanish,Desc,Sum,7.8,2500,Crime,1,"['Cast Member A', 'Cast Member B', 'Cast Member C', 'Cast Member D']",https://x/3.jpg
tt4,Delta Mini,4,15,2018,2019,6,40,tvMiniSeries,UK,English,Plot,Sum,7.0,1200,Thriller,0,"['Lead Actor', 'Supporting Actor', 'Third Cast Member Here']",https://x/4.jpg
"""


def test_all_netflix_tasks(tmp_path: Path) -> None:
    csv_file = tmp_path / "netflix_list.csv"
    csv_file.write_text(SAMPLE_CSV, encoding="utf-8")

    header, rows = load_netflix_csv(str(csv_file))
    col_idx = {name: i for i, name in enumerate(header)}
    assert len(rows) == 4
    assert rows[0][col_idx["title"]] == "Alpha, Show"

    high = filter_high_rated_first_five(rows, col_idx, min_rating=7.5)
    assert len(high) == 2
    assert all(len(r) == 5 for r in high)
    assert [r[0] for r in high] == ["tt1", "tt3"]

    eng = list(iter_english_after_year(rows, col_idx, after_year=2015))
    assert [r[col_idx["imdb_id"]] for r in eng] == ["tt1", "tt4"]

    long_casts = list(LongCastIterator(rows, col_idx["cast"], min_length=50))
    assert len(long_casts) == 3

    adult_cnt, avg_pop = compute_adult_and_popular_stats(rows, col_idx, min_votes=1000)
    assert adult_cnt == 1
    assert abs(avg_pop - ((8.2 + 7.8 + 7.0) / 3)) < 1e-6

    mean_rating, titles = find_above_avg_multi_episode_titles(rows, col_idx, min_episodes=10)
    assert abs(mean_rating - ((8.2 + 6.0 + 7.8 + 7.0) / 4)) < 1e-6
    assert titles == ["Alpha, Show", "Gamma Series"]
