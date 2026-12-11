"""Validate engineering handoff metadata without executing commands or reading artifacts."""
import argparse
import json
import re
from pathlib import Path

ROLES = ('skill-atlas', 'coding-standards', 'code-oracle', 'evolith', 'closeout')
SHA = re.compile(r'[0-9a-f]{40}(?:[0-9a-f]{24})?\Z')
DIGEST = re.compile(r'[0-9a-f]{64}\Z')
CHECKS = ('baseline', 'candidate', 'regression', 'limitations')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(packet):
    require(isinstance(packet, dict), 'packet must be an object')
    require(set(packet) == {'version', 'task', 'project', 'base', 'candidate', 'artifacts', 'roles'}, 'unexpected or missing fields')
    require(type(packet['version']) is int and packet['version'] == 1, 'unsupported version')
    for key in ('task', 'project'):
        require(isinstance(packet[key], str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', packet[key]), 'invalid ' + key)
    for key in ('base', 'candidate'):
        require(isinstance(packet[key], str) and SHA.fullmatch(packet[key]), 'invalid ' + key)
    artifacts = packet['artifacts']
    require(isinstance(artifacts, dict) and set(artifacts) <= set(CHECKS), 'invalid artifact categories')
    for key, value in artifacts.items():
        require(isinstance(value, str) and DIGEST.fullmatch(value), 'invalid artifact digest: ' + key)
    roles = packet['roles']
    require(isinstance(roles, dict) and set(roles) == set(ROLES), 'invalid roles')
    for role, receipt in roles.items():
        require(isinstance(receipt, dict) and set(receipt) == {'status', 'candidate'}, 'invalid receipt: ' + role)
        require(receipt['status'] in ('pending', 'reported', 'blocked', 'skipped'), 'invalid status')
        require(receipt['candidate'] == packet['candidate'], 'stale receipt: ' + role)
    missing = sorted(set(CHECKS) - set(artifacts))
    pending = sorted(role for role in ROLES if roles[role]['status'] != 'reported')
    return {'schema_valid': True, 'missing_artifacts': missing, 'unreported_roles': pending,
            'metadata_complete': not missing and not pending,
            'evidence_verified': False, 'release_authorized': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('packet')
    a = p.parse_args()
    try:
        result = validate(json.loads(Path(a.packet).read_text()))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        p.exit(2, 'invalid packet: ' + str(exc) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['metadata_complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
