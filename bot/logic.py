def resolve_solution(answers: dict[str, str]) -> str:
    """
    Возвращает ключ решения:
    website | tg_bot | mini_service | consulting
    """
    q1 = answers.get("q1")
    q2 = answers.get("q2")
    q3 = answers.get("q3")

    if q1 == "clarity":
        return "consulting"

    if q2 == "strategy" and q3 == "idea_only":
        return "consulting"

    if q1 == "automation":
        return "tg_bot"

    if q1 == "idea" and (q3 == "spec" or q2 == "ux_auto"):
        return "mini_service"

    if q1 == "leads" and q2 in {"speed", "budget"}:
        return "website"

    if q1 == "leads" and q3 == "audience":
        return "tg_bot"

    return "website"
