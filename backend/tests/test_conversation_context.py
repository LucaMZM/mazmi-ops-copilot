from app.conversation_context import documentary_history, documentary_queries

HISTORY = [
    {"role": "user", "content": "¿Cuánto dura el periodo de prueba?"},
    {"role": "assistant", "content": "Información de otro tema."},
    {"role": "user", "content": "¿Qué exige la política de vacaciones?"},
    {"role": "assistant", "content": "Una respuesta anterior, no evidencia."},
]


def test_standalone_question_ignores_prior_topics():
    question = "¿Cuál es el límite para alojamiento en Madrid?"
    selected = documentary_history(question, HISTORY)
    assert selected == []
    assert documentary_queries(question, selected) == (question, question)


def test_elliptical_followup_keeps_only_last_exchange():
    selected = documentary_history("¿De quién?", HISTORY)
    assert selected == HISTORY[-2:]
    semantic, lexical = documentary_queries("¿De quién?", selected)
    assert semantic == HISTORY[-2]["content"] + "\n¿De quién?"
    assert lexical == HISTORY[-2]["content"]
    assert HISTORY[-1]["content"] not in semantic


def test_explicit_reference_keeps_context_without_using_assistant_as_evidence():
    question = "¿Se aplica esa política también a becarios?"
    selected = documentary_history(question, HISTORY)
    assert selected == HISTORY[-2:]
    semantic, lexical = documentary_queries(question, selected)
    assert lexical == question
    assert HISTORY[-2]["content"] in semantic
    assert HISTORY[0]["content"] not in semantic
    assert HISTORY[-1]["content"] not in semantic


def test_followup_with_no_history_remains_a_normal_question():
    assert documentary_history("¿Cuánto?", []) == []
    assert documentary_queries("¿Cuánto?", []) == ("¿Cuánto?", "¿Cuánto?")
