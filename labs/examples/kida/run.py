# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["kida-templates==0.16.1"]
# ///
from kida import Environment

template = Environment().from_string(
    "{{ user.name }}{% for book in books %} · {{ book.title }}{% end %}"
)
keys = sorted(template.required_context())
print(keys)
assert keys == ["books", "user"]
print(template.render(user={"name": "Ada"}, books=[{"title": "Rivers"}]))
