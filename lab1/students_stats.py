"""Student marks analyzer using lists, dictionaries, conditionals, and loops."""

import os
from typing import Dict, List


EXPECTED_FILES = ("math.txt", "statistics.txt", "physics.txt", "student_names.txt")
SUBJECTS = ("math", "statistics", "physics")


def verify_and_collect_files(directory: str) -> Dict[str, str]:
    """Use os.listdir() to discover and verify all required mark files."""
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Directory not found: {directory}")

    discovered = {}
    for entry in os.listdir(directory):
        full_path = os.path.join(directory, entry)
        if os.path.isfile(full_path) and entry in EXPECTED_FILES:
            discovered[entry] = full_path

    missing = [name for name in EXPECTED_FILES if name not in discovered]
    if missing:
        raise FileNotFoundError(f"Missing required files in {directory}: {missing}")

    return discovered


def read_names(filepath: str) -> List[str]:
    names: List[str] = []
    with open(filepath, "r", encoding="utf-8") as handle:
        for line in handle:
            cleaned = line.strip()
            if cleaned:
                names.append(cleaned)
    return names


def read_scores(filepath: str) -> List[int]:
    scores: List[int] = []
    with open(filepath, "r", encoding="utf-8") as handle:
        for line in handle:
            cleaned = line.strip()
            if cleaned:
                scores.append(int(cleaned))
    return scores


def build_gradebook(files_map: Dict[str, str]) -> Dict[str, Dict[str, int]]:
    names = read_names(files_map["student_names.txt"])
    subject_lists: Dict[str, List[int]] = {}
    for subj in SUBJECTS:
        subject_lists[subj] = read_scores(files_map[f"{subj}.txt"])
        if len(subject_lists[subj]) != len(names):
            raise ValueError(
                f"Length mismatch for {subj}: {len(subject_lists[subj])} vs {len(names)} students"
            )

    gradebook: Dict[str, Dict[str, int]] = {}
    for idx, student_name in enumerate(names):
        gradebook[student_name] = {
            subj: subject_lists[subj][idx] for subj in SUBJECTS
        }
    return gradebook


def analyze_gradebook(gradebook: Dict[str, Dict[str, int]]) -> None:
    student_averages: List[tuple] = []

    print("=== 1. Середня оцінка кожного студента ===")
    for student, marks in gradebook.items():
        total = 0
        count = 0
        for score in marks.values():
            total += score
            count += 1
        avg_score = total / count
        student_averages.append((student, avg_score))
        print(f"студент: {student} , середня оцінка: {avg_score:.2f}")

    # Sort descending by average score
    top_students = sorted(student_averages, key=lambda item: item[1], reverse=True)
    print("\n=== 2. Топ-3 студенти з найвищими середніми оцінками ===")
    for rank in range(min(3, len(top_students))):
        name, avg_val = top_students[rank]
        print(f"Студент {rank + 1}: {name} (середня оцінка: {avg_val:.2f})")

    total_students = len(gradebook)
    print("\n=== 3. Загальна статистика по предметах ===")
    print(f"Загальна кількість студентів: {total_students}")

    best_by_subject: List[tuple] = []
    for subj in SUBJECTS:
        scores_list: List[int] = []
        top_name = ""
        top_score = -1
        for student, marks in gradebook.items():
            val = marks[subj]
            scores_list.append(val)
            if val > top_score:
                top_score = val
                top_name = student

        subj_avg = sum(scores_list) / len(scores_list)
        subj_min = min(scores_list)
        subj_max = max(scores_list)
        print(
            f"предмет: {subj} , середня оцінка {subj_avg:.2f} , "
            f"min оцінка: {subj_min} , max оцінка: {subj_max}"
        )
        best_by_subject.append((subj, top_name, top_score))

    print("\n=== 4. Найвищий бал по кожному предмету ===")
    for idx, (subj, best_student, best_mark) in enumerate(best_by_subject, start=1):
        print(f"Предмет {idx}: {subj} | студент: {best_student} , оцінка: {best_mark}")

    below_50: List[tuple] = []
    for student, avg_val in student_averages:
        if avg_val < 50:
            below_50.append((student, avg_val))

    print("\n=== 5. Студенти із середньою оцінкою нижче 50 ===")
    print(f"Кількість студентів з оцінкою нижче 50: {len(below_50)}")
    for idx, (student, avg_val) in enumerate(below_50, start=1):
        print(f"Студент {idx}: {student} ({avg_val:.2f})")


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    marks_dir = os.path.join(base_dir, "student_marks")
    files_map = verify_and_collect_files(marks_dir)
    gradebook = build_gradebook(files_map)
    analyze_gradebook(gradebook)


if __name__ == "__main__":
    main()
