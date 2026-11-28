"""
Тесты для лабораторной работы №4 — Вариант 12
Запуск: pytest -v
"""

import pytest
from generators import (
    two_letter_combinations,
    function_values,
    filter_long_cities,
    task1_demo,
    task2_demo,
    task3_demo,
    f,
)


# ------------------------------------------------------------------
# Задание 1
# ------------------------------------------------------------------

def test_two_letter_first_values():
    gen = two_letter_combinations()
    assert next(gen) == "aa"
    assert next(gen) == "ab"
    assert next(gen) == "ac"


def test_two_letter_count():
    """Всего должно быть 26*26 = 676 сочетаний."""
    combos = list(two_letter_combinations())
    assert len(combos) == 676
    assert combos[0] == "aa"
    assert combos[-1] == "zz"


def test_task1_demo_default():
    result = task1_demo(50)
    assert len(result) == 50
    assert result[0] == "aa"
    assert result[25] == "az"   # 26-я комбинация (индекс 25) — az
    assert result[26] == "ba"   # 27-я комбинация (индекс 26) — ba


def test_task1_demo_too_many():
    """Если запросить больше, чем есть — вернуть всё, что есть."""
    result = task1_demo(1000)
    assert len(result) == 676


# ------------------------------------------------------------------
# Задание 2
# ------------------------------------------------------------------

def test_f_function():
    # f(0) = -2
    assert abs(f(0) - (-2.0)) < 1e-9
    # f(1) = 0.1 + 5 - 2 = 3.1
    assert abs(f(1) - 3.1) < 1e-9


def test_function_values_first():
    gen = function_values(-5.0, 7.0)
    first = next(gen)
    # f(-5) = 0.1*25 + 5*(-5) - 2 = 2.5 - 25 - 2 = -24.5
    assert abs(first - (-24.5)) < 1e-9


def test_task2_demo_count():
    result = task2_demo(-5.0, 7.0, 20)
    assert len(result) == 20


def test_function_values_invalid_range():
    with pytest.raises(ValueError):
        list(function_values(10, 5))   # a > b


def test_function_values_invalid_step():
    with pytest.raises(ValueError):
        list(function_values(0, 10, step=-0.1))


def test_function_values_no_collections():
    """Проверяем, что генератор действительно ленивый (не создаёт список заранее)."""
    gen = function_values(0, 1, step=0.01)
    # Берём только одно значение — генератор не должен «съесть» весь диапазон
    val = next(gen)
    assert isinstance(val, float)


# ------------------------------------------------------------------
# Задание 3
# ------------------------------------------------------------------

def test_filter_long_cities_basic():
    line = "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск"
    result = task3_demo(line, 3)
    assert len(result) == 3
    assert result[0] == "Москва"              # 6 символов
    assert result[1] == "Санкт-Петербург"     # длинный
    assert result[2] == "Казань"              # 6 символов


def test_filter_long_cities_all_short():
    line = "Уфа Омск Тула"
    result = task3_demo(line, 3)
    assert result == []


def test_filter_long_cities_empty():
    with pytest.raises(ValueError):
        filter_long_cities("")


def test_filter_long_cities_next():
    line = "Москва Санкт-Петербург Новосибирск"
    gen = filter_long_cities(line)
    assert next(gen) == "Москва"
    assert next(gen) == "Санкт-Петербург"
    assert next(gen) == "Новосибирск"
    with pytest.raises(StopIteration):
        next(gen)


def test_task3_demo_fewer_than_requested():
    line = "Москва Уфа"
    result = task3_demo(line, 5)
    assert result == ["Москва"]


# ------------------------------------------------------------------
# Параллельные версии
# ------------------------------------------------------------------

def test_task1_parallel_matches_seq():
    from parallel_generators import two_letter_combinations_seq, two_letter_combinations_parallel
    assert two_letter_combinations_seq() == two_letter_combinations_parallel(workers=2)


def test_task3_parallel_matches_seq():
    from parallel_generators import filter_long_cities_seq, filter_long_cities_parallel
    line = "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск"
    assert filter_long_cities_seq(line) == filter_long_cities_parallel(line, workers=2)


def test_task1_parallel_demo():
    from parallel_generators import task1_parallel
    result = task1_parallel(10, workers=2)
    assert len(result) == 10
    assert result[0] == "aa"
