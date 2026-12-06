"""Bounded context for explicitly dependent documentary follow-ups."""

import re

from .evidence import normalize

_EXPLICIT_REFERENCE = re.compile(
    r"\b(eso|aquello|lo anterior|en ese caso|en este caso|"
    r"es[ea] (?:plazo|politica|norma|regla|requisito|documento|importe|dato|limite|condicion)|"
    r"dich[oa]s? (?:plazo|politica|norma|regla|documento|importe|requisito)|"
    r"that (?:rule|policy|document|limit|amount|deadline)|in that case|the above)\b"
)
_ELLIPTICAL = re.compile(
    r"(?:(?:y|and) )?(?:de quien|para quien|quien|quienes|cuando|donde|cuanto|cuanta|"
    r"cuantos|cuantas|por que|como|who|when|where|why|how much|how many)"
)


def documentary_history(question: str, history: list[dict]) -> list[dict]:
    """Never prepend earlier topics to a self-contained question.

    For an explicit reference or an elliptical follow-up, retain only the last
    exchange. Assistant text is conversation context, not retrieval evidence.
    """
    query = normalize(question).strip("¿?¡!. ")
    if not (_EXPLICIT_REFERENCE.search(query) or _ELLIPTICAL.fullmatch(query)):
        return []
    for index in range(len(history) - 1, -1, -1):
        if history[index]["role"] == "user":
            return history[index : index + 2]
    return []


def documentary_queries(question: str, history: list[dict]) -> tuple[str, str]:
    """Semantic and lexical queries use user-authored text only."""
    previous = next((message["content"] for message in history if message["role"] == "user"), "")
    if not previous:
        return question, question
    # An elliptical follow-up has almost no lexical terms on its own.
    lexical = previous if _ELLIPTICAL.fullmatch(normalize(question).strip("¿?¡!. ")) else question
    return (previous + "\n" + question)[-12000:], lexical
