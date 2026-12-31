"""Exercise the arithmetic in generated Vic3 files without running a campaign."""
from pathlib import Path
import math
import os
import re

root = Path(__file__).resolve().parents[1] / "common"


def source(folder, name="pressure"):
    return (root / folder / ("zz_itf_" + name + ".txt")).read_text(encoding="utf-8-sig")


def block(text, key):
    start = text.index("{", text.index(key + " = {"))
    depth = 0
    for pos in range(start, len(text)):
        depth += int(text[pos] == "{") - int(text[pos] == "}")
        if not depth:
            return text[start + 1:pos]
    raise ValueError(key)


def evaluate(expr, state):
    # Only the arithmetic subset used by this module. Conditions are tested separately.
    tokens = iter(re.findall(r'\S+', expr + " }"))

    def inner():
        result = 0
        for op in tokens:
            if op == "}":
                return result
            assert next(tokens) == "="
            token = next(tokens)
            if token == "{":
                value = inner()
            elif token.startswith("var:itfp_"):
                value = state[token[9:]]
            else:
                value = float(token)
            if op == "value":
                result = value
            elif op == "add":
                result += value
            elif op == "subtract":
                result -= value
            elif op == "multiply":
                result *= value
            elif op == "divide":
                result /= value
            elif op == "min":
                result = max(result, value)
            elif op == "max":
                result = min(result, value)
            else:
                raise ValueError(op)
        raise ValueError(expr)
    return inner()


# Verify the native institution too. A duplicate base reduction would freeze revolutions.
game = Path(os.environ.get("VIC3_GAME","E:/Steam/steamapps/common/Victoria 3/game"))
law = block((root / "laws/zz_itf.txt").read_text(encoding="utf-8-sig"), "law_itf_digital_surveillance")
bonus = block(source("static_modifiers"), "itfp_network")
def revolution(scope):
    return float(re.search(r"country_revolution_progress_mult\s*=\s*(-?[0-9.]+)",scope)[1])
native = game / "common/institutions/00_institutions.txt"
if native.exists():
    base = block(native.read_text(encoding="utf-8-sig"),"institution_home_affairs")
    assert math.isclose(5*(revolution(base)+revolution(law)), -0.70)
    assert math.isclose(5*(revolution(base)+revolution(law)+revolution(bonus)), -0.90)
fx = source("scripted_effects")
assert "NOT = { has_journal_entry = je_itfp_pressure }" in fx
assert "add_journal_entry = { type = je_itfp_pressure }" in fx
sv = source("script_values")
pulse = source("on_actions", "abundant_depression")
assert pulse.count("itfp_quarter = yes") == 1
assert "itfp_month value = 1" in pulse and "itfp_month < 2" in pulse
assert "itfp_month add = 1" in pulse and "remove_variable = itfp_month" in pulse
assert fx.count("every_scope_state") == 1 and "every_scope_pop" not in fx
assert "remove_variable = itfp_half" in fx and "set_variable = itfp_half" in fx
assert "itfp_review >= 45" in fx and "remove_modifier = itfp_disruption" in fx
assert "itfp_disconnect = yes" in source("on_actions")
assert "remove_modifier = itfp_network" in block(fx, "itfp_disconnect")
assert "itfp_connected value = 0" in block(fx, "itfp_disconnect")
assert all(k not in fx + sv for k in ("add_radicals", "add_civil_war_progress", "add_loyalists"))
assert "itfp_level" not in block(sv, "itfp_dissatisfaction")
assert "itfp_connected" not in block(sv, "itfp_dissatisfaction")

def calculate(name, s):
    return evaluate(block(sv, "itfp_" + name), s)

def assign(name, s):
    return evaluate(block(fx, "name = itfp_" + name + " value"), s)

def network(s):
    online = block(sv, 'itfp_online')
    assert "net_total_income < 0 scaled_debt > 0.75" in online
    assert "multiply = 0.5" in online
    s["density"] = assign("density",s)
    return evaluate(re.sub(r"#.*","",online.split("if =")[0]), s)

s = dict(level=5, millions=10, power=500, compute=150, unemployment=70,
         radical_share=60, shortfall=40, prices=20, service=0, latent=0)
for power, compute, expected in [(500,150,5),(0,150,0),(500,0,0),(500,3,2.5),(500,0.2,1),(500,1,2),(500,5,3),(500,20,4),(500,50,5),(200,150,2)]:
    assert network(dict(s,power=power,compute=compute)) == expected
for level in range(6):
    s.update(level=level,connected=level)
    assert calculate("dissatisfaction",s) == 50
    assert calculate("mobilization",s) == 84 - 10*level
    assert math.isclose(assign("strength",s), level/5)

def quarter(s):
    s['d'] = calculate('dissatisfaction',s)
    s['m'] = calculate('mobilization',s)
    s['strength'] = assign('strength',s)
    s['visible'] = assign('visible',s)
    s['latent'] = calculate('latent_next',s)
    return assign('review',s)

for _ in range(11):
    assert quarter(s) < 45
assert s['latent'] > 0
supplied = dict(s, service=100)
outage = dict(s, connected=0)
repeal = dict(s, level=0, connected=0)
steady = quarter(s)
assert quarter(supplied) < steady < quarter(outage) < quarter(repeal)
assert steady < 45 <= assign('review',repeal)
assert all(row['d']==50 for row in (supplied,outage,repeal,s))
for name, row in [('connected',s),('outage',outage),('repeal',repeal)]:
    print(name, 'D',row['d'],'M',row['m'],'visible',row['visible'],'review',round(assign('review',row),2))
print('Generated pressure script checks passed')
