"""Check the default issue forms and templates in .github/ISSUE_TEMPLATE.

GitHub silently drops an invalid form from "New issue" in every rmmf-org repository, so a mistake must be caught
before it reaches main. The form rules follow GitHub's issue-forms schema
(https://json.schemastore.org/github-issue-forms.json), plus this organization's own issue types.

Usage: python scripts/check_issue_templates.py [folder]     exit 0: all valid, 1: problems found
"""
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ISSUE_TYPES = ("Task", "Bug", "Feature", "Initiative", "Epic")
FORM_KEYS = {"name", "description", "title", "labels", "projects", "assignees", "type", "body"}
# Field type: the attributes it may have.
FIELDS = {
    "markdown": {"value"},
    "input": {"label", "description", "placeholder", "value"},
    "textarea": {"label", "description", "placeholder", "value", "render"},
    "dropdown": {"label", "description", "multiple", "options", "default"},
    "checkboxes": {"label", "description", "options"},
    "upload": {"label", "description"},
}
# The only fields GitHub accepts `validations: required:` on. (A checkbox is required option by option.)
CAN_BE_REQUIRED = ("input", "textarea", "dropdown", "upload")


def is_text(value):
    return isinstance(value, str) and value.strip() != ""


def missing_text(data, keys):
    return [f"`{key}` must be text that is not empty" for key in keys if not is_text(data.get(key))]


def unknown_keys(data, allowed):
    return [f"unknown key `{key}`" for key in data if key not in allowed]


def repeated(values):
    return sorted({value for value in values if values.count(value) > 1})


def check_type(data):
    if "type" in data and data["type"] not in ISSUE_TYPES:
        return [f"`type: {data['type']}` is not one of the organization's issue types ({', '.join(ISSUE_TYPES)})"]
    return []


def current_quarter():
    today = datetime.now(timezone.utc)
    return today.year, (today.month - 1) // 3 + 1


def ended_quarters(options, now=None):
    """Options such as "2026 Q4" that name a quarter before the current one (UTC): nobody can target those."""
    now = now or current_quarter()
    problems = []
    for option in options:
        match = re.fullmatch(r"(\d{4}) Q([1-4])", option.strip())
        if match and (int(match[1]), int(match[2])) < now:
            problems.append(f"option `{option}` is a quarter that has ended: remove it and add the next one")
    return problems


def check_options(kind, options):
    if not isinstance(options, list) or not options:
        return ["`options` must be a list that is not empty"]
    if kind == "dropdown":
        if not all(is_text(option) for option in options):
            return ["every option must be text (put quotes around words such as Yes, No and numbers)"]
        return [f"option `{option}` is repeated" for option in repeated(options)] + ended_quarters(options)
    problems = []
    for option in options:
        if not isinstance(option, dict) or not is_text(option.get("label")):
            problems.append("every checkbox option needs a `label`")
        elif not isinstance(option.get("required", False), bool):
            problems.append("a checkbox option's `required` must be true or false")
    return problems


def check_default(default, options):
    """A dropdown's `default` is the position of one of its options, counting from 0."""
    count = len(options) if isinstance(options, list) else 0
    if isinstance(default, bool) or not isinstance(default, int) or not 0 <= default < count:
        return [f"`default: {default}` must be a whole number from 0 to {count - 1}, the position of one of the options"]
    return []


def check_field(field):
    if not isinstance(field, dict):
        return ["must be a set of keys (type, id, attributes)"]
    kind = field.get("type")
    if not isinstance(kind, str) or kind not in FIELDS:
        return [f"`type: {kind}` is not a form field ({', '.join(FIELDS)})"]

    allowed = {"type", "attributes"}
    if kind != "markdown":
        allowed.add("id")
    if kind in CAN_BE_REQUIRED:
        allowed.add("validations")
    elif "validations" in field:
        return [f"a {kind} field cannot have `validations`"]
    problems = unknown_keys(field, allowed)

    if "id" in field and not re.fullmatch(r"[A-Za-z0-9_-]+", str(field["id"])):
        problems.append("`id` may hold only letters, digits, - and _")

    attributes = field.get("attributes")
    if not isinstance(attributes, dict):
        return problems + ["`attributes` is missing"]
    problems += unknown_keys(attributes, FIELDS[kind])
    problems += missing_text(attributes, ["value" if kind == "markdown" else "label"])
    if "options" in FIELDS[kind]:
        problems += check_options(kind, attributes.get("options"))
    if "default" in attributes:
        problems += check_default(attributes["default"], attributes.get("options"))

    validations = field.get("validations", {})
    if not isinstance(validations, dict):
        problems.append("`validations` must be a set of keys")
    else:
        problems += unknown_keys(validations, {"required", "accept"} if kind == "upload" else {"required"})
        if not isinstance(validations.get("required", False), bool):
            problems.append("`required` must be true or false")
    return problems


def check_form(data):
    problems = unknown_keys(data, FORM_KEYS) + missing_text(data, ["name", "description"]) + check_type(data)
    if "title" in data and not is_text(data["title"]):
        problems.append("`title` is empty: GitHub refuses the form, so leave the line out")
    body = data.get("body")
    if not isinstance(body, list) or not body:
        return problems + ["`body` must be a list of fields that is not empty"]
    for number, field in enumerate(body, 1):
        problems += [f"body field {number}: {problem}" for problem in check_field(field)]
    fields = [field for field in body if isinstance(field, dict)]
    if all(field.get("type") == "markdown" for field in fields):
        problems.append("`body` needs at least one field a person can fill in")
    problems += [f"id `{i}` is repeated" for i in repeated([str(f["id"]) for f in fields if "id" in f])]
    return problems


def check_markdown(text):
    match = re.match(r"---\r?\n(.*?)\r?\n---[ \t]*(\r?\n|$)", text, re.DOTALL)
    if not match:
        return ["must start with front matter between two `---` lines"]
    data = yaml.safe_load(match.group(1))
    if not isinstance(data, dict):
        return ["front matter must be a set of keys"]
    # An empty `title` is fine here: only forms refuse it.
    return missing_text(data, ["name", "about"]) + check_type(data)


def check_config(data):
    problems = unknown_keys(data, {"blank_issues_enabled", "contact_links"})
    if not isinstance(data.get("blank_issues_enabled", True), bool):
        problems.append("`blank_issues_enabled` must be true or false")
    links = data.get("contact_links", [])
    if not isinstance(links, list):
        return problems + ["`contact_links` must be a list"]
    for number, link in enumerate(links, 1):
        if not isinstance(link, dict):
            problems.append(f"contact link {number}: must have name, url and about")
            continue
        problems += [f"contact link {number}: {problem}" for problem in missing_text(link, ["name", "url", "about"])]
        if is_text(link.get("url")) and not re.match(r"https?://\S+$", link["url"]):
            problems.append(f"contact link {number}: `url` must be a web address")
    return problems


def check_file(path):
    try:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".md":
            return check_markdown(text)
        data = yaml.safe_load(text)
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        return ["cannot be read as YAML: " + " ".join(str(error).split())]
    if not isinstance(data, dict):
        return ["must be a set of keys"]
    return check_config(data) if path.stem == "config" else check_form(data)


def main(folder):
    files = sorted(path for path in Path(folder).glob("*") if path.suffix in (".yml", ".yaml", ".md"))
    if not files:
        print(f"::error::no issue forms or templates found in {folder}")
        return 1
    failed = 0
    for path in files:
        problems = check_file(path)
        failed += bool(problems)
        print(f"{'FAIL' if problems else 'ok  '} {path}")
        for problem in problems:
            print(f"::error file={path}::{problem}")
    print(f"{len(files)} files checked, {failed} with problems")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".github/ISSUE_TEMPLATE"))
