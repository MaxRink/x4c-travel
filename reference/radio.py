"""Policy examples only. No transport, crypto or credentials."""
from math import isfinite

def allowance(baseline, usable=736, days=21):
    if any(not isfinite(x) or x < 0 for x in (baseline,usable,days)) or days==0:
        raise ValueError('invalid energy input')
    budget=usable/days
    return max(0.0,min(.05*budget,budget-baseline))

def window(*,battery, manual=False, travel=False, busy=False, normal_wake=True,
           now=None, attempts=(), misses=0, remaining=None, estimate=None):
    """Seconds to advertise. Caller records auto attempts before turning radio on."""
    if busy or battery is None or not 5<=battery<=100: return 0
    if manual: return 20
    if not travel or not normal_wake or battery<15 or misses>=2: return 0
    if any(x is None or not isfinite(x) or x<0 for x in (now,remaining,estimate)):return 0
    if estimate<=0 or estimate>remaining: return 0
    if any(not isfinite(t) or t<0 or t>now for t in attempts):return 0
    if sum(now-t<86400 for t in attempts)>=4:return 0
    if any(now-t<1800 for t in attempts):return 0
    return 4

def session(elapsed, idle, *, committed=False, cancelled=False, connected=True):
    if not (isfinite(elapsed) and isfinite(idle) and 0<=idle<=elapsed):return 'close'
    if committed or cancelled or not connected or elapsed>=60 or idle>=5:return 'close'
    return 'continue'

def latest_check(subject, previous, event, now):
    """Only trusted source evidence changes this field, never the receipt time."""
    if not isfinite(now) or now<0: return None
    if previous is not None and not 0<=previous<=now: return None
    if event.get('subject')!=subject or event.get('verified') is not True: return previous
    if event.get('kind') not in ('user-confirmed-online','issuer-observation'):return previous
    at=event.get('at')
    if type(at) is not int or not 0<=at<=now:return previous
    return at if previous is None else max(at,previous)

def preview(*,test_build, isolated, active, same_binding, current, awake,
            age, original, test_label):
    if not all(x is True for x in (test_build,isolated,active,same_binding,current,
                                   awake,original,test_label)):return 'clear'
    return 'test-only' if 0<=age<15 else 'clear'
