from database.models import Programs


def get_all_programs():
    return Programs.objects().all()


def is_adhoc(program):
    return bool((program.config or {}).get("adhoc"))


def get_target_programs():
    """Programs that were added as real targets (not one-off ad-hoc runs)."""
    return [program for program in Programs.objects().all() if not is_adhoc(program)]


def get_adhoc_programs():
    """One-off recon targets, kept apart from the program list."""
    return [program for program in Programs.objects().all() if is_adhoc(program)]


def get_program_by_scope(domain):
    return Programs.objects(scopes=domain).first()
