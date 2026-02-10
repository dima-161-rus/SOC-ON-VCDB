import random
from typing import List, Sequence, Tuple, TypeVar

T = TypeVar("T")


def split_items(items: Sequence[T], ratios: Tuple[float, float, float], seed: int) -> Tuple[List[T], List[T], List[T]]:
    if len(ratios) != 3:
        raise ValueError("split ratios must have 3 values")
    total = sum(ratios)
    if total <= 0:
        raise ValueError("split ratios must sum to > 0")
    r0, r1, r2 = [r / total for r in ratios]

    items = list(items)
    rnd = random.Random(seed)
    rnd.shuffle(items)

    n = len(items)
    n0 = int(n * r0)
    n1 = int(n * r1)
    n2 = n - n0 - n1
    if n2 < 0:
        n2 = 0

    train = items[:n0]
    dev = items[n0 : n0 + n1]
    test = items[n0 + n1 : n0 + n1 + n2]
    return train, dev, test
