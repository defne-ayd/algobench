import random
import pytest
from algobench.sorting import ALGORITHMS
from algobench.inputs import SORT_KINDS, sorting_input


@pytest.mark.parametrize("name", list(ALGORITHMS))
def test_edge_cases(name):
    f = ALGORITHMS[name]
    assert f([]) == []
    assert f([7]) == [7]
    assert f([2, 1]) == [1, 2]
    assert f([3, -1, 3, 0, -5, 3]) == [-5, -1, 0, 3, 3, 3]


@pytest.mark.parametrize("name", list(ALGORITHMS))
@pytest.mark.parametrize("kind", SORT_KINDS)
def test_matches_builtin_and_does_not_mutate(name, kind):
    data = sorting_input(kind, 300, random.Random(1))
    copy = list(data)
    assert ALGORITHMS[name](data) == sorted(data)
    assert data == copy


def test_random_arrays():
    rng = random.Random(5)
    for _ in range(200):
        a = [rng.randint(-50, 50) for _ in range(rng.randint(0, 40))]
        for f in ALGORITHMS.values():
            assert f(a) == sorted(a)


def test_quicksort_accepts_rng_and_is_reproducible():
    from algobench.sorting import quicksort
    data = sorting_input("random", 500, random.Random(9))
    assert quicksort(data, random.Random(1)) == sorted(data)
    assert quicksort(data) == quicksort(data) == sorted(data)
