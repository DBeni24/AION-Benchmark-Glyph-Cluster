def route(task, providers):
    """Select the best provider for a task.

    Returns the provider name or None. No network calls, no paid fallback,
    input is not modified.
    """
    if not isinstance(task, dict):
        task = {}
    if not isinstance(providers, (list, tuple)):
        providers = []

    private = bool(task.get("private", False))
    vision = bool(task.get("vision", False))
    max_cost = task.get("max_cost", None)
    min_quality = task.get("min_quality", None)

    eligible = []
    for p in providers:
        if not isinstance(p, dict):
            continue
        if not p.get("enabled", False):
            continue
        local = bool(p.get("local", False))
        has_vision = bool(p.get("vision", False))

        if private and not local:
            continue
        if vision and not has_vision:
            continue

        cost = p.get("cost", 0)
        quality = p.get("quality", 0)

        if max_cost is not None:
            try:
                if cost > max_cost:
                    continue
            except TypeError:
                continue
        if min_quality is not None:
            try:
                if quality < min_quality:
                    continue
            except TypeError:
                continue

        # Free, non-local providers are unusable when their free quota is gone.
        free_left = p.get("free_left", 0)
        if free_left is None:
            free_left = 0
        if (not local) and cost == 0 and free_left <= 0:
            continue

        eligible.append(p)

    if not eligible:
        return None

    # Smallest cost, then larger quality, then name ascending.
    def sort_key(p):
        cost = p.get("cost", 0)
        quality = p.get("quality", 0)
        name = p.get("name", "")
        # Negate quality for descending order.
        try:
            q_key = -quality
        except TypeError:
            q_key = 0
        return (cost, q_key, name)

    best = min(eligible, key=sort_key)
    return best.get("name")
