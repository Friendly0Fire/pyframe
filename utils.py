"""Generic"""

def is_subset(subset, full_set):
    """Checks whether subset is a subset of full_set."""

    def recurse_is_subset(subset, full_set):
        if isinstance(full_set, list) and isinstance(subset, list):
            if len(full_set) < len(subset):
                yield False
            for v1, v2 in zip(subset, full_set):
                yield is_subset(v1, v2)
        elif isinstance(full_set, dict) and isinstance(subset, dict):
            subset = {}
            for k, v in full_set.items():
                if k in subset:
                    subset[k] = v
            yield subset == subset
        else:
            yield subset == full_set

    return all(recurse_is_subset(subset, full_set))
