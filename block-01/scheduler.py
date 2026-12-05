def pick(jobs, available, remaining):
    if not available:
        return None

    best = None
    best_priority = None
    for job in jobs:
        if not isinstance(job, dict):
            continue
        if job.get("state") != "queued":
            continue

        cost = job.get("cost")
        # Cost must be a non-negative integer (bool is not accepted).
        if isinstance(cost, bool) or not isinstance(cost, int):
            continue
        if cost < 0:
            continue
        try:
            if cost > remaining:
                continue
        except TypeError:
            continue

        if "priority" not in job or "id" not in job:
            continue
        priority = job["priority"]

        if best is None or priority > best_priority:
            best = job
            best_priority = priority
            # Ties keep the earlier (input order) entry: strict '>' above.

    return best["id"] if best is not None else None
