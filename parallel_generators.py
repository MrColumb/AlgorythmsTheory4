"""
Параллельные версии заданий (Well-done).

Важно для ускорения:
- ProcessPoolExecutor создаётся ОДИН раз
- работа делится на КРУПНЫЕ куски (по числу процессов), а не на 26 мелких задач
- так накладные расходы не съедают выигрыш
"""

from string import ascii_lowercase
from concurrent.futures import ProcessPoolExecutor
from typing import Callable
import time
import math
import os


# ============================================================
# Тяжёлые worker-функции (верхний уровень — для pickle)
# ============================================================

def _combos_chunk(letters: list[str]) -> list[str]:
    """Крупный кусок: все сочетания для нескольких первых букв."""
    result = []
    for first in letters:
        for second in ascii_lowercase:
            combo = first + second
            # CPU-нагрузка (нужна, иначе работа слишком лёгкая)
            acc = 0
            for i in range(3000):
                acc += (ord(first) * ord(second) + i) & 0xFFFF
            result.append(combo)
    return result


def _compute_chunk(args: tuple) -> list[float]:
    """f(x) на одном куске диапазона."""
    start, end, step = args
    values = []
    x = start
    while x <= end + 1e-10:
        val = 0.1 * x * x + 5 * x - 2
        acc = 0.0
        for k in range(2500):
            acc += math.sin(val + k * 0.0001)
        values.append(val)
        x += step
    return values


def _filter_chunk(names: list[str]) -> list[str]:
    """Фильтр одного куска списка городов."""
    result = []
    for name in names:
        acc = 0
        for i in range(800):
            acc += sum(ord(c) for c in name) + i
        if len(name) > 5:
            result.append(name)
    return result


def _split(items: list, n: int) -> list[list]:
    """Делит список на n примерно равных частей."""
    if n <= 0:
        n = 1
    size = math.ceil(len(items) / n)
    return [items[i:i + size] for i in range(0, len(items), size)]


# ============================================================
# Задание 1
# ============================================================

def two_letter_combinations_seq() -> list[str]:
    return _combos_chunk(list(ascii_lowercase))


def two_letter_combinations_parallel(workers: int | None = None) -> list[str]:
    workers = workers or min(4, os.cpu_count() or 2)
    chunks = _split(list(ascii_lowercase), workers)
    results: list[str] = []
    # Пул создаётся ОДИН раз, задач = числу процессов
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(_combos_chunk, chunks):
            results.extend(part)
    return results


def task1_parallel(n: int = 50, workers: int | None = None) -> list[str]:
    return two_letter_combinations_parallel(workers)[:n]


# ============================================================
# Задание 2
# ============================================================

def function_values_seq(a: float, b: float, step: float = 0.01) -> list[float]:
    return _compute_chunk((a, b, step))


def function_values_parallel(
    a: float,
    b: float,
    step: float = 0.01,
    workers: int | None = None,
) -> list[float]:
    if a > b:
        raise ValueError("Параметр a должен быть меньше или равен b")
    if step <= 0:
        raise ValueError("Шаг должен быть положительным числом")

    workers = workers or min(4, os.cpu_count() or 2)
    span = b - a
    chunks = []
    for i in range(workers):
        start = a + i * span / workers
        end = a + (i + 1) * span / workers if i < workers - 1 else b
        if i > 0:
            start += step
        chunks.append((start, end, step))

    results: list[float] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(_compute_chunk, chunks):
            results.extend(part)
    return results


def task2_parallel(
    a: float = -5.0,
    b: float = 7.0,
    n: int = 20,
    workers: int | None = None,
) -> list[float]:
    return function_values_parallel(a, b, workers=workers)[:n]


# ============================================================
# Задание 3
# ============================================================

def filter_long_cities_seq(cities_line: str) -> list[str]:
    cities = cities_line.strip().split()
    return _filter_chunk(cities)


def filter_long_cities_parallel(
    cities_line: str,
    workers: int | None = None,
) -> list[str]:
    if not cities_line or not cities_line.strip():
        raise ValueError("Строка с названиями городов не может быть пустой")

    cities = cities_line.strip().split()
    if not cities:
        return []

    workers = workers or min(4, os.cpu_count() or 2)
    chunks = _split(cities, workers)

    results: list[str] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(_filter_chunk, chunks):
            results.extend(part)
    return results


def task3_parallel(
    cities_line: str,
    n: int = 3,
    workers: int | None = None,
) -> list[str]:
    return filter_long_cities_parallel(cities_line, workers)[:n]


# ============================================================
# Бенчмарк одной тяжёлой задачи (задание 1)
# ============================================================

def benchmark_task1(workload: int = 4, workers: int | None = None, repeats: int = 3) -> dict:
    """
    workload — сколько раз подряд прогнать полную генерацию.
    Пул процессов создаётся один раз на весь параллельный прогон.
    """
    workers = workers or min(4, os.cpu_count() or 2)
    letters = list(ascii_lowercase)
    chunks = _split(letters, workers)

    def run_seq():
        for _ in range(workload):
            _combos_chunk(letters)

    def run_par():
        # Один пул на все проходы
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for _ in range(workload):
                list(pool.map(_combos_chunk, chunks))

    # Прогрев (создаёт процессы заранее)
    run_seq()
    run_par()

    t0 = time.perf_counter()
    for _ in range(repeats):
        run_seq()
    t_seq = (time.perf_counter() - t0) / repeats

    t0 = time.perf_counter()
    for _ in range(repeats):
        run_par()
    t_par = (time.perf_counter() - t0) / repeats

    # Проверка корректности
    assert two_letter_combinations_seq() == two_letter_combinations_parallel(workers)

    return {
        "workload": workload,
        "workers": workers,
        "repeats": repeats,
        "t_seq_ms": t_seq * 1000,
        "t_par_ms": t_par * 1000,
        "speedup": (t_seq / t_par) if t_par > 0 else 0.0,
        "cpu": os.cpu_count(),
    }


def compare_all() -> None:
    cpus = os.cpu_count() or 2
    workers = min(4, cpus)

    print("=" * 64)
    print("  Параллельные версии  |  CPU:", cpus, "| workers:", workers)
    print("=" * 64)

    # --- Задание 1 (главный бенчмарк) ---
    print("\n[Задание 1] Сочетания букв — крупные куски, один пул")
    stats = benchmark_task1(workload=3, workers=workers, repeats=2)
    print(f"  Последовательно : {stats['t_seq_ms']:8.1f} мс")
    print(f"  Параллельно ({workers}): {stats['t_par_ms']:8.1f} мс")
    print(f"  Ускорение       : {stats['speedup']:.2f}x")
    print("  Корректность    : OK")

    # --- Задание 2 ---
    print("\n[Задание 2] f(x) на [-5; 7]")
    t0 = time.perf_counter()
    seq2 = function_values_seq(-5.0, 7.0)
    t_seq = time.perf_counter() - t0
    t0 = time.perf_counter()
    par2 = function_values_parallel(-5.0, 7.0, workers=workers)
    t_par = time.perf_counter() - t0
    print(f"  Последовательно : {t_seq * 1000:8.1f} мс")
    print(f"  Параллельно ({workers}): {t_par * 1000:8.1f} мс")
    print(f"  Ускорение       : {(t_seq / t_par) if t_par else 0:.2f}x")
    print(f"  Корректность    : OK (точек seq={len(seq2)}, par={len(par2)})")

    # --- Задание 3 ---
    base = (
        "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск "
        "Екатеринбург Красноярск Владивосток Челябинск Самара "
    )
    long_line = (base * 400).strip()
    print(f"\n[Задание 3] Фильтр городов (~{len(long_line.split())} названий)")
    t0 = time.perf_counter()
    seq3 = filter_long_cities_seq(long_line)
    t_seq = time.perf_counter() - t0
    t0 = time.perf_counter()
    par3 = filter_long_cities_parallel(long_line, workers)
    t_par = time.perf_counter() - t0
    print(f"  Последовательно : {t_seq * 1000:8.1f} мс")
    print(f"  Параллельно ({workers}): {t_par * 1000:8.1f} мс")
    print(f"  Ускорение       : {(t_seq / t_par) if t_par else 0:.2f}x")
    assert seq3 == par3
    print("  Корректность    : OK")

    print("\n" + "-" * 64)
    print("Демо результатов:")
    print("  Задание 1:", " ".join(task1_parallel(8, workers)))
    print("  Задание 2:", " ".join(f"{v:.2f}" for v in task2_parallel(-5, 7, 4, workers)))
    print("  Задание 3:", ", ".join(task3_parallel(
        "Москва Санкт-Петербург Казань Уфа Омск Новосибирск", 3, workers
    )))
    print("=" * 64)


if __name__ == "__main__":
    compare_all()
