import os
from typing import Any, Dict

from jinja2 import Environment, FileSystemLoader, select_autoescape


def _templates_dir() -> str:
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")


def render_template(name: str, context: Dict[str, Any]) -> str:
    env = Environment(
        loader=FileSystemLoader(_templates_dir()),
        autoescape=select_autoescape(enabled_extensions=()),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template(name)
    return template.render(**context)
