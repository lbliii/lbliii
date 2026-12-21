# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["kida-templates==0.16.1", "jinja2==3.1.6"]
# ///
"""Change one field without changing the template's top-level inputs."""
from jinja2 import Environment as Jinja, meta
from kida import Environment

jinja = Jinja()
for field in ("name", "display_name"):
    src = "{{ user." + field + " }}{% for book in books %} · {{ book.title }}{% endfor %}"
    names = meta.find_undeclared_variables(jinja.parse(src))
    template = Environment().from_string(src.replace("endfor", "end"))
    assert names == template.required_context() == {"user", "books"}
    assert template.depends_on() == {"user." + field, "books"}
    print("Jinja names:", sorted(names), "| Kida paths:", sorted(template.depends_on()))
    ctx = {"user": {field: "Ada"}, "books": [{"title": "Rivers"}]}
    assert jinja.from_string(src).render(ctx) == template.render(**ctx) == "Ada · Rivers"
