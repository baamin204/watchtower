from database.models import Subdomains, LiveSubdomains, Http, Ports, DnsRecord


def get_program_counts(program_name):
    return {
        "subdomains": Subdomains.objects(program_name=program_name).count(),
        "lives": LiveSubdomains.objects(program_name=program_name).count(),
        "public_lives": LiveSubdomains.objects(
            program_name=program_name, tag="public"
        ).count(),
        "http": Http.objects(program_name=program_name).count(),
        "ports": Ports.objects(program_name=program_name).count(),
        "dns": DnsRecord.objects(program_name=program_name).count(),
    }
