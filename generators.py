"""
Лабораторная работа №4 — Вариант 12
Функции-генераторы и встроенные функции Python
"""

from string import ascii_lowercase
from typing import Generator, Iterator
import math


# ============================================================
# Задание №1
# Генератор всех сочетаний из двух букв латинского алфавита
# ============================================================

def two_letter_combinations() -> Generator[str, None, None]:
    """
    Генератор, который возвращает все сочетания из двух букв
    латинского алфавита (aa, ab, ac, ..., zz).
    """
    for first in ascii_lowercase:
        for second in ascii_lowercase:
            yield first + second


def task1_demo(n: int = 50) -> list[str]:
    """Возвращает первые n сочетаний."""
    gen = two_letter_combinations()
    result = []
    try:
        for _ in range(n):
            result.append(next(gen))
    except StopIteration:
        pass
    return result


# ============================================================
# Задание №2
# Функция-генератор значений f(x) = 0.1*x² + 5*x - 2
# ============================================================

def f(x: float) -> float:
    """Целевая функция: f(x) = 0.1*x² + 5*x - 2"""
    return 0.1 * x ** 2 + 5 * x - 2


def function_values(a: float, b: float, step: float = 0.01) -> Generator[float, None, None]:
    """
    Функция-генератор, выдающая значения f(x) в диапазоне [a; b]
    с шагом step. Коллекции внутри не используются.
    """
    if a > b:
        raise ValueError("Параметр a должен быть меньше или равен b")
    if step <= 0:
        raise ValueError("Шаг должен быть положительным числом")

    x = a
    # Используем небольшой допуск, чтобы не пропустить b из-за погрешности float
    while x <= b + 1e-10:
        yield f(x)
        x += step


def task2_demo(a: float = -5.0, b: float = 7.0, n: int = 20) -> list[float]:
    """Возвращает первые n значений функции-генератора."""
    gen = function_values(a, b)
    result = []
    try:
        for _ in range(n):
            result.append(next(gen))
    except StopIteration:
        pass
    return result


# ============================================================
# Задание №3
# filter + next — города длиной > 5 символов
# ============================================================

def filter_long_cities(cities_line: str) -> Iterator[str]:
    """
    Возвращает итератор (через filter), который отдаёт только
    названия городов длиной больше 5 символов.
    """
    if not cities_line or not cities_line.strip():
        raise ValueError("Строка с названиями городов не может быть пустой")

    cities = cities_line.strip().split()
    return filter(lambda name: len(name) > 5, cities)


def task3_demo(cities_line: str, n: int = 3) -> list[str]:
    """
    Извлекает первые n городов длиной > 5 с помощью next.
    """
    gen = filter_long_cities(cities_line)
    result = []
    try:
        for _ in range(n):
            result.append(next(gen))
    except StopIteration:
        # Если городов меньше, чем запрошено — просто возвращаем то, что есть
        pass
    return result

def run_console_demo() -> None:
    print("=" * 60)
    print("Лабораторная работа №4 — Вариант 12")
    print("=" * 60)

    # --- Задание 1 ---
    print("\n[Задание 1] Первые 50 сочетаний из двух букв:")
    combos = task1_demo(50)
    for i, combo in enumerate(combos, 1):
        print(f"{combo}", end="  ")
        if i % 10 == 0:
            print()
    print()

    # --- Задание 2 ---
    print("\n[Задание 2] Первые 20 значений f(x) = 0.1x² + 5x − 2, x ∈ [-5; 7]:")
    values = task2_demo(-5.0, 7.0, 20)
    for i, val in enumerate(values, 1):
        print(f"{val:10.4f}", end="  ")
        if i % 5 == 0:
            print()
    print()

    # --- Задание 3 ---
    print("\n[Задание 3] Города длиной > 5 символов (первые 3):")
    example = "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск"
    print(f"Входная строка: {example}")
    long_cities = task3_demo(example, 3)
    for city in long_cities:
        print(f"  → {city}")

    print("\n" + "=" * 60)
    print("Демонстрация завершена.")


if __name__ == "__main__":
    run_console_demo()
