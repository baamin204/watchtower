import fnmatch


def _normalize(value):
    return (value or "").strip().lower().rstrip(".")


def matches_wildcard(domain, wildcard):
    """Match a hostname against a scope entry.

    Scope entries can be an exact host ("api.example.com"), a suffix scope
    ("example.com", which also covers every subdomain) or a wildcard
    ("*.design.example.com").
    """
    domain = _normalize(domain)
    wildcard = _normalize(wildcard)

    if not domain or not wildcard:
        return False

    if wildcard.startswith("*."):
        base = wildcard[2:]
        return domain == base or domain.endswith("." + base)

    if "*" in wildcard or "?" in wildcard or "[" in wildcard:
        return fnmatch.fnmatch(domain, wildcard)

    return domain == wildcard or domain.endswith("." + wildcard)


def get_matching_scope(subdomain_name, scopes, ooscopes):
    """Return the in-scope entry that covers `subdomain_name`, else None.

    An out-of-scope match always wins, even when a broader scope also matches.
    """
    name = _normalize(subdomain_name)
    if not name:
        return None

    for ooscope in ooscopes or []:
        if matches_wildcard(name, ooscope):
            return None

    matches = [scope for scope in scopes or [] if matches_wildcard(name, scope)]
    if not matches:
        return None

    # Prefer the most specific entry (longest pattern) so a hit under
    # *.design.example.com is recorded against that scope, not example.com.
    return max(matches, key=lambda scope: len(_normalize(scope)))


def is_in_scope(subdomain_name, scopes, ooscopes):
    return get_matching_scope(subdomain_name, scopes, ooscopes) is not None
