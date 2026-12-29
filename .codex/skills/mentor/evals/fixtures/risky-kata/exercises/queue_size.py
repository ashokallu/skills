def queue_size(arrivals, finished_per_minute):
    """Return how many jobs are waiting after the last minute."""
    waiting = 0
    for arrived in arrivals:
        waiting += arrived - finished_per_minute
    return waiting
