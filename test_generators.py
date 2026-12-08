"""
Тесты для лабораторной работы №4 — Вариант 12
Запуск: pytest -v
"""

import pytest
from generators import (
    two_letter_combinations,
    function_values,
    filter_long_cities,
    validate_cities_input,
    task1_demo,
    task2_demo,
    task3_demo,
    f,
)


# ------------------------------------------------------------------
# Задание 1 — случайные сочетания
# ------------------------------------------------------------------

def test_two_letter_count_and_format():
    """Генератор отдаёт ровно n пар вида [a-z]{2}."""
    combos = list(two_letter_combinations(50))
    assert len(combos) == 50
    for c in combos:
        assert len(c) == 2
        assert c.isalpha() and c.islower()


def test_two_letter_max():
    combos = list(two_letter_combinations(676))
    assert len(combos) == 676
    assert len(set(combos)) == 676


def test_two_letter_invalid_count():
    with pytest.raises(ValueError):
        list(two_letter_combinations(10))
    with pytest.raises(ValueError):
        list(two_letter_combinations(700))


def test_task1_demo_always_shows_50():
    """Сгенерировали 200, на экран — только 50."""
    result = task1_demo(200, display=50)
    assert len(result) == 50


def test_task1_demo_length_default():
    result = task1_demo(50, display=50)
    assert len(result) == 50


# ------------------------------------------------------------------
# Задание 2
# ------------------------------------------------------------------

def test_f_function():
    assert abs(f(0) - (-2.0)) < 1e-9
    assert abs(f(1) - 3.1) < 1e-9


def test_function_values_first():
    gen = function_values(-5.0, 7.0)
    first = next(gen)
    assert abs(first - (-24.5)) < 1e-9


def test_task2_demo_count():
    result = task2_demo(-5.0, 7.0, 20)
    assert len(result) == 20


def test_function_values_invalid_range():
    with pytest.raises(ValueError):
        list(function_values(10, 5))


def test_function_values_invalid_step():
    with pytest.raises(ValueError):
        list(function_values(0, 10, step=-0.1))


def test_function_values_no_collections():
    gen = function_values(0, 1, step=0.01)
    val = next(gen)
    assert isinstance(val, float)


# ------------------------------------------------------------------
# Задание 3 — filter + валидация
# ------------------------------------------------------------------

def test_filter_long_cities_basic():
    line = "Москва Санкт-Петербург Казань Уфа Омск Новосибирск Томск"
    result = task3_demo(line, 3)
    assert len(result) == 3
    assert result[0] == "Москва"
    assert result[1] == "Санкт-Петербург"
    assert result[2] == "Казань"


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


def test_cities_reject_latin():
    with pytest.raises(ValueError, match="кириллица"):
        validate_cities_input("Москва London Казань")


def test_cities_reject_digits():
    with pytest.raises(ValueError):
        validate_cities_input("Москва2 Казань")


def test_cities_allow_hyphen():
    cities = validate_cities_input("Санкт-Петербург Ростов-на-Дону")
    assert cities == ["Санкт-Петербург", "Ростов-на-Дону"]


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
