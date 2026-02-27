import re
from typing import Iterable, List, Tuple


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^[\d\s()+\-]{8,20}$")


def normalize_name(name: str) -> str:
    return " ".join(name.strip().lower().split())


def validate_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(email.strip()))


def validate_phone(phone: str) -> bool:
    return bool(PHONE_PATTERN.match(phone.strip()))


def levenshtein_distance(a: str, b: str) -> int:
    """Calcula distância de Levenshtein usando programação dinâmica."""

    a = normalize_name(a)
    b = normalize_name(b)

    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)

    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            insert_cost = current[j - 1] + 1
            delete_cost = prev[j] + 1
            replace_cost = prev[j - 1] + (ca != cb)
            current.append(min(insert_cost, delete_cost, replace_cost))
        prev = current
    return prev[-1]


def find_similar_names(target: str, names: Iterable[str], threshold: int = 3) -> List[Tuple[str, int]]:
    """Retorna nomes próximos ao alvo ordenados pela menor distância."""

    scored = []
    for candidate in names:
        score = levenshtein_distance(target, candidate)
        if score <= threshold:
            scored.append((candidate, score))

    return sorted(scored, key=lambda item: item[1])
