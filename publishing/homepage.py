"""Render trusted project templates with escaped catalogue values."""

from datetime import date

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError


def render_homepage(homepage, catalogue, *, report_base="", example=None):
    roots = [homepage] if example is None else [example, homepage]
    env = Environment(loader=FileSystemLoader(roots), autoescape=True,
                      undefined=StrictUndefined, trim_blocks=True, lstrip_blocks=True)
    env.filters["month_year"] = lambda value: date.fromisoformat(value[:7] + "-01").strftime("%B %Y")
    reports = sorted(catalogue["reports"], key=lambda row: row["date"] or "", reverse=True)
    try:
        template = env.get_template("example.html" if example else "index.html")
        return template.render(catalogue=catalogue, reports=reports, report_base=report_base)
    except TemplateError as error:
        raise ValueError(f"Cannot render homepage {homepage}: {error}") from error
