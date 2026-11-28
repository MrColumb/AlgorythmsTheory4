"""
Дополнительно (уровень Well-done):
Многопоточная/параллельная версия генератора сочетаний
и сравнение производительности с обычной версией.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from string import ascii_lowercase
import time
from generators import two_letter_combinations


def sequential_heavy(count: int = 200_000) -> int:
    """Тяжёлая последовательная работа: многократно проходим по генератору."""
    total = 0
    gen = two_letter_combinations()
    for i, combo in enumerate(gen):
        # Небольшая «полезная» нагрузка
        total += sum(ord(c) for c in combo)
        if i + 1 >= count:
            break
    return total


def parallel_heavy(count: int = 200_000, workers: int = 4) -> int:
    """
    Параллельная версия: разбиваем работу по первой букве
    и обрабатываем в разных потоках.
    """
    letters = list(ascii_lowercase)
    per_worker = count // workers

    def work(first_letters: list[str], limit: int) -> int:
        total = 0
        produced = 0
        for first in first_letters:
            for second in ascii_lowercase:
                combo = first + second
                total += sum(ord(c) for c in combo)
                produced += 1
                if produced >= limit:
                    return total
        return total

    chunk_size = max(1, len(letters) // workers)
    chunks = [letters[i:i + chunk_size] for i in range(0, len(letters), chunk_size)]

    results = []
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [
            executor.submit(work, chunk, per_worker)
            for chunk in chunks
        ]
        for future in as_completed(futures):
            results.append(future.result())

    return sum(results)


def benchmark(count: int = 200_000, runs: int = 5) -> None:
    print("=" * 60)
    print("Сравнение производительности (уровень Well-done)")
    print("=" * 60)

    # Прогрев
    sequential_heavy(10_000)
    parallel_heavy(10_000)

    # Последовательная версия
    t0 = time.perf_counter()
    for _ in range(runs):
        sequential_heavy(count)
    t_seq = time.perf_counter() - t0

    # Параллельная версия
    t0 = time.perf_counter()
    for _ in range(runs):
        parallel_heavy(count)
    t_par = time.perf_counter() - t0

    print(f"Объём работы         : {count:,} итераций")
    print(f"Количество прогонов  : {runs}")
    print(f"Последовательная     : {t_seq:.4f} с")
    print(f"Параллельная (4 потока): {t_par:.4f} с")
    if t_par > 0:
        speedup = t_seq / t_par
        print(f"Ускорение            : {speedup:.2f}x")
        if speedup > 1:
            print("→ Параллельная версия быстрее")
        else:
            print("→ На малом объёме накладные расходы потоков больше выигрыша")
    print("=" * 60)


if __name__ == "__main__":
    benchmark()
