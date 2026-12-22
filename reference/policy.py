"""Synthetic specification examples. No issuance, secrets, payment or BLE I/O."""
def view(kind, *, permitted=False, eligible=False, pilot=False, revoked=False,
         time_ok=True, expired=False, sleeping=False, reviewed=False, opted=False):
    if revoked or expired or not time_ok:
        return 'neutral' if sleeping else 'check-original'
    if sleeping:
        if kind == 'personal-id' and permitted and eligible and reviewed and opted:
            return 'personal-id'
        if kind == 'bc100-bound' and pilot and eligible and reviewed and opted:
            return 'pilot-copy'
        return 'neutral'
    if kind == 'bc100-bound':
        return 'pilot-copy' if pilot and eligible else 'navigator'
    if kind in {'app-only','interrail-mobile','rotating','payer','bonus-proof'}:
        return 'official'
    if kind in {'event','boarding','voucher','personal-id','request'} and permitted and eligible:
        return 'temporary'
    return 'details'

def reminder(hours):
    if hours is None or hours < 0 or hours >= 24:
        return 'open-online'
    return 'remind-soon' if hours >= 18 else 'last-checked'

def classify_update(old, new):
    # Source payloads must be authenticated separately.
    keys = ('holder', 'operating', 'service', 'day', 'origin', 'destination')
    if not all(old.get(k) and new.get(k) for k in keys):
        return 'review'
    if any(old[k]!=new[k] for k in keys):
        return 'separate'
    if new['rev'] < old['rev']: return 'reject'
    if new['rev'] == old['rev']:
        return 'noop' if new == old else 'review'
    return 'replace' if new.get('issued') is True else 'review'

def next_action(armed, fresh_press, connected, session_ok, uncertain):
    if uncertain: return 'disarm-and-check'
    return 'trigger' if armed and fresh_press and connected and session_ok else 'none'

def candidates(records, category, phone=False, extra_power=True, external_network=True):
    # A and B classify personal device needs only. Merchant connectivity is separate.
    allowed={'A','B'}
    if extra_power: allowed.add('C')
    if external_network: allowed.add('D')
    if phone: allowed.add('E')
    return sorted((r for r in records if r['use']==category and r['class'] in allowed),key=lambda r:int(r['rank']))

