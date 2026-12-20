# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["jinja2==3.1.6","kida-templates==0.16.1"]
# ///

"""Print the exact Jinja2 and Kida outputs used in the browser."""
import json
from itertools import product

import jinja2
import kida

receipt = kida.Environment().from_string("Order\n{% if paid %}  Paid\n{% endif %}End")
modifiers = {
    "None": "{% if paid %}",
    "Trim before if": "{%- if paid %}",
    "Trim after if": "{% if paid -%}",
    "Both sides of if": "{%- if paid -%}",
}
samples = []
for paid, trim, strip, minus in product([True, False], [False, True], [False, True], modifiers):
    env = jinja2.Environment(trim_blocks=trim, lstrip_blocks=strip)
    source = "Order\n  " + modifiers[minus] + "\n  Paid\n  {% endif %}\nEnd"
    out = env.from_string(source).render(paid=paid)
    reference = receipt.render(paid=paid)
    if trim and strip and minus == "None":
        assert out == reference
    samples.append(dict(paid="Paid" if paid else "Unpaid", trim="On" if trim else "Off",
                        strip="On" if strip else "Off", minus=minus, source=source,
                        out=out, reference=reference))
print(json.dumps(samples, indent=2))
