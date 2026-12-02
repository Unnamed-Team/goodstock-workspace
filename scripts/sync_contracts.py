from __future__ import annotations

import json
from pathlib import Path
from typing import Final

EXPECTED_ENUM_KEYS: Final[dict[str, list[str]]] = {
    "scenarios": ["sim_lider", "live_camera"],
    "event_types": [
        "SHELF_REMOVAL",
        "SHELF_RETURN",
        "POS_SALE",
        "ORDER_RESERVED",
        "ORDER_DELIVERED",
        "ORDER_CANCELLED",
        "RESTOCK_COMPLETED",
        "HUMAN_ADJUSTMENT",
        "PHANTOM_INJECTED",
    ],
    "alert_statuses": [
        "PENDING_REVIEW",
        "APPROVED_ADJUSTMENT",
        "RETURNED_TO_SHELF",
        "DISMISSED",
    ],
    "alert_kinds": [
        "UNRECONCILED_REMOVAL_WINDOW",
        "LOW_CONFIDENCE_VISION",
        "PHANTOM_STOCK_DETECTED",
    ],
    "human_resolution_actions": [
        "APPROVE_ADJUSTMENT",
        "MARK_RETURNED",
        "DISMISS",
    ],
    "urgency_levels": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
    "ws_frame_types": [
        "STATE_SNAPSHOT",
        "INVENTORY_UPDATED",
        "ALERT_UPDATED",
        "SCENARIO_RESET",
        "EVENT_ACK",
    ],
    "rescue_sources": ["gemini_flash", "groq_fast", "deterministic_ram"],
}

PRIMITIVE_PY_TYPES: Final[dict[str, str]] = {
    "str": "str",
    "int": "int",
    "float": "float",
    "bool": "bool",
}

PRIMITIVE_TS_SCHEMAS: Final[dict[str, str]] = {
    "str": "z.string()",
    "int": "z.int()",
    "float": "z.number()",
    "bool": "z.boolean()",
}


def load_json_object(path: Path) -> dict[str, object]:
    raw: object = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return raw


def extract_string_list(container: dict[str, object], key: str) -> list[str]:
    value = container.get(key)
    if not isinstance(value, list) or not value:
        raise ValueError(f"Expected non-empty list for '{key}'")
    items: list[str] = []
    for item in value:
        if not isinstance(item, str) or not item:
            raise ValueError(f"Expected non-empty string item in '{key}'")
        items.append(item)
    if len(set(items)) != len(items):
        raise ValueError(f"Duplicate entries in '{key}'")
    return items


def validate_ws_contract(contract: dict[str, object]) -> None:
    if contract.get("version") != "1.0.0":
        raise ValueError("ws_events.json version must be '1.0.0'")
    if contract.get("encoding") != "msgpack":
        raise ValueError("ws_events.json encoding must be 'msgpack'")
    for enum_key, expected_values in EXPECTED_ENUM_KEYS.items():
        actual_values = extract_string_list(contract, enum_key)
        if actual_values != expected_values:
            raise ValueError(f"Mismatch for '{enum_key}': {actual_values} != {expected_values}")
    events_section = contract.get("events")
    if not isinstance(events_section, dict):
        raise ValueError("Missing 'events' section in ws_events.json")
    descriptors = events_section.get("descriptors")
    if not isinstance(descriptors, dict):
        raise ValueError("Missing 'events.descriptors' in ws_events.json")
    if set(descriptors.keys()) != set(EXPECTED_ENUM_KEYS["event_types"]):
        raise ValueError("Event descriptors must match 'event_types'")


def verify_optional_contracts(contracts_dir: Path) -> None:
    catalog_path = contracts_dir / "catalog_lider_demo.json"
    if catalog_path.exists():
        catalog = load_json_object(catalog_path)
        required_catalog_keys = {
            "store_id",
            "store_name",
            "currency",
            "reconciliation_window_seconds",
            "low_confidence_threshold",
            "products",
            "causal_links",
        }
        if not required_catalog_keys.issubset(catalog.keys()):
            raise ValueError("catalog_lider_demo.json is missing required top-level keys")
        products = catalog.get("products")
        causal_links = catalog.get("causal_links")
        if not isinstance(products, list) or not products:
            raise ValueError("catalog_lider_demo.json must contain a non-empty 'products' list")
        if not isinstance(causal_links, list):
            raise ValueError("catalog_lider_demo.json must contain a 'causal_links' list")
        sku_ids: set[str] = set()
        for product in products:
            if not isinstance(product, dict):
                raise ValueError("Each product in catalog_lider_demo.json must be an object")
            sku_id = product.get("sku_id")
            if not isinstance(sku_id, str) or not sku_id:
                raise ValueError("Each product must define a non-empty 'sku_id'")
            sku_ids.add(sku_id)
        for link in causal_links:
            if not isinstance(link, dict):
                raise ValueError("Each causal link in catalog_lider_demo.json must be an object")
            trigger = link.get("trigger_sku_id")
            dependent = link.get("dependent_sku_id")
            if trigger not in sku_ids or dependent not in sku_ids:
                raise ValueError("Causal link references unknown SKU ID")

    anchors_schema_path = contracts_dir / "store_anchors.schema.json"
    if anchors_schema_path.exists():
        anchors_schema = load_json_object(anchors_schema_path)
        if anchors_schema.get("type") != "object":
            raise ValueError("store_anchors.schema.json root type must be 'object'")
        expected_required = {"scene_id", "spz_asset_url", "backroom_origin", "cameras", "bays"}
        required_raw = anchors_schema.get("required")
        if not isinstance(required_raw, list) or set(required_raw) != expected_required:
            raise ValueError("store_anchors.schema.json required keys mismatch")
        defs_raw = anchors_schema.get("$defs")
        expected_defs = {"Vec3", "BackroomOrigin", "CameraAnchor", "BayAnchor"}
        if not isinstance(defs_raw, dict) or not expected_defs.issubset(defs_raw.keys()):
            raise ValueError("store_anchors.schema.json missing expected '$defs'")


def format_py_num(value: object, py_kind: str) -> str:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"Expected numeric constraint, got {value!r}")
    if py_kind == "float":
        return repr(float(value))
    return str(int(value))


def format_ts_num(value: object) -> str:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError(f"Expected numeric constraint, got {value!r}")
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def format_py_literal_alias(alias_name: str, values: list[str]) -> list[str]:
    quoted = ", ".join(f'"{val}"' for val in values)
    single_line = f"type {alias_name} = Literal[{quoted}]"
    if len(single_line) <= 96:
        return [single_line]
    lines = [f"type {alias_name} = Literal["]
    for val in values:
        lines.append(f'    "{val}",')
    lines.append("]")
    return lines


def render_python_field(field: dict[str, object], known_symbols: set[str]) -> str:
    field_name = field.get("name")
    if not isinstance(field_name, str) or not field_name:
        raise ValueError("Field missing 'name'")

    nullable = bool(field.get("nullable", False))
    has_default = bool(field.get("has_default", False))
    default_val = field.get("default")
    ge_val = field.get("ge")
    le_val = field.get("le")

    prim_type = field.get("type")
    ref_type = field.get("ref")
    list_of = field.get("list_of")
    inline_enum = field.get("inline_enum")

    base_py_type: str
    prim_kind = ""
    if isinstance(prim_type, str):
        if prim_type not in PRIMITIVE_PY_TYPES:
            raise ValueError(f"Unknown primitive type '{prim_type}'")
        base_py_type = PRIMITIVE_PY_TYPES[prim_type]
        prim_kind = prim_type
    elif isinstance(ref_type, str):
        if ref_type not in known_symbols:
            raise ValueError(f"Unknown referenced symbol '{ref_type}'")
        base_py_type = ref_type
    elif isinstance(list_of, str):
        elem_py = PRIMITIVE_PY_TYPES.get(list_of, list_of)
        if list_of not in PRIMITIVE_PY_TYPES and list_of not in known_symbols:
            raise ValueError(f"Unknown list element symbol '{list_of}'")
        base_py_type = f"list[{elem_py}]"
    elif isinstance(inline_enum, list) and inline_enum:
        enum_items: list[str] = []
        for item in inline_enum:
            if not isinstance(item, str) or not item:
                raise ValueError(f"Invalid inline_enum value in '{field_name}'")
            enum_items.append(f'"{item}"')
        base_py_type = f"Literal[{', '.join(enum_items)}]"
    else:
        raise ValueError(f"Invalid type specification on field '{field_name}'")

    full_py_type = f"{base_py_type} | None" if nullable else base_py_type

    field_args: list[str] = []
    if has_default and (ge_val is not None or le_val is not None):
        if default_val is None:
            field_args.append("default=None")
        elif isinstance(default_val, str):
            field_args.append(f'default="{default_val}"')
        else:
            field_args.append(f"default={format_py_num(default_val, prim_kind)}")
    if ge_val is not None:
        field_args.append(f"ge={format_py_num(ge_val, prim_kind)}")
    if le_val is not None:
        field_args.append(f"le={format_py_num(le_val, prim_kind)}")

    if field_args:
        return f"    {field_name}: {full_py_type} = Field({', '.join(field_args)})"

    if has_default:
        if default_val is None:
            return f"    {field_name}: {full_py_type} = None"
        if isinstance(default_val, str):
            return f'    {field_name}: {full_py_type} = "{default_val}"'
        if isinstance(default_val, bool):
            return f"    {field_name}: {full_py_type} = {'True' if default_val else 'False'}"
        return f"    {field_name}: {full_py_type} = {format_py_num(default_val, prim_kind)}"

    return f"    {field_name}: {full_py_type}"


def render_ts_field(field: dict[str, object], known_symbols: set[str]) -> str:
    field_name = field.get("name")
    if not isinstance(field_name, str) or not field_name:
        raise ValueError("Field missing 'name'")

    nullable = bool(field.get("nullable", False))
    has_default = bool(field.get("has_default", False))
    default_val = field.get("default")
    client_optional = bool(field.get("client_optional", False))
    ge_val = field.get("ge")
    le_val = field.get("le")

    prim_type = field.get("type")
    ref_type = field.get("ref")
    list_of = field.get("list_of")
    inline_enum = field.get("inline_enum")

    expr: str
    if isinstance(prim_type, str):
        if prim_type not in PRIMITIVE_TS_SCHEMAS:
            raise ValueError(f"Unknown primitive type '{prim_type}'")
        expr = PRIMITIVE_TS_SCHEMAS[prim_type]
    elif isinstance(ref_type, str):
        if ref_type not in known_symbols:
            raise ValueError(f"Unknown referenced symbol '{ref_type}'")
        expr = f"{ref_type}Schema"
    elif isinstance(list_of, str):
        if list_of in PRIMITIVE_TS_SCHEMAS:
            elem_ts = PRIMITIVE_TS_SCHEMAS[list_of]
        elif list_of in known_symbols:
            elem_ts = f"{list_of}Schema"
        else:
            raise ValueError(f"Unknown list element symbol '{list_of}'")
        expr = f"z.array({elem_ts})"
    elif isinstance(inline_enum, list) and inline_enum:
        enum_items: list[str] = []
        for item in inline_enum:
            if not isinstance(item, str) or not item:
                raise ValueError(f"Invalid inline_enum value in '{field_name}'")
            enum_items.append(f'"{item}"')
        expr = f"z.enum([{', '.join(enum_items)}])"
    else:
        raise ValueError(f"Invalid type specification on field '{field_name}'")

    if ge_val is not None:
        expr = f"{expr}.min({format_ts_num(ge_val)})"
    if le_val is not None:
        expr = f"{expr}.max({format_ts_num(le_val)})"
    if nullable:
        expr = f"{expr}.nullable()"
    if has_default:
        if client_optional:
            expr = f"{expr}.optional()"
        elif default_val is None:
            expr = f"{expr}.default(null)"
        elif isinstance(default_val, str):
            expr = f'{expr}.default("{default_val}")'
        elif isinstance(default_val, bool):
            expr = f"{expr}.default({'true' if default_val else 'false'})"
        else:
            expr = f"{expr}.default({format_ts_num(default_val)})"

    return f"  {field_name}: {expr},"


def generate_python_module(contract: dict[str, object]) -> str:
    enums_raw = contract.get("enums")
    models_raw = contract.get("models")
    if not isinstance(enums_raw, list) or not isinstance(models_raw, list):
        raise ValueError("ws_events.json must define 'enums' and 'models' lists")

    lines: list[str] = [
        "from typing import Literal",
        "",
        "from pydantic import BaseModel, ConfigDict, Field",
    ]

    known_symbols: set[str] = set()

    for enum_entry in enums_raw:
        if not isinstance(enum_entry, dict):
            raise ValueError("Invalid enum descriptor")
        enum_name = enum_entry.get("name")
        source_key = enum_entry.get("source_key")
        if not isinstance(enum_name, str) or not isinstance(source_key, str):
            raise ValueError("Enum descriptor requires string 'name' and 'source_key'")
        values = extract_string_list(contract, source_key)
        lines.append("")
        lines.extend(format_py_literal_alias(enum_name, values))
        known_symbols.add(enum_name)

    for model_entry in models_raw:
        if not isinstance(model_entry, dict):
            raise ValueError("Invalid model descriptor")
        model_name = model_entry.get("name")
        fields_raw = model_entry.get("fields")
        if not isinstance(model_name, str) or not isinstance(fields_raw, list) or not fields_raw:
            raise ValueError("Model descriptor requires 'name' and non-empty 'fields'")

        lines.append("")
        lines.append("")
        lines.append(f"class {model_name}(BaseModel):")
        lines.append('    model_config = ConfigDict(extra="forbid")')
        lines.append("")
        for field_raw in fields_raw:
            if not isinstance(field_raw, dict):
                raise ValueError(f"Invalid field descriptor in '{model_name}'")
            lines.append(render_python_field(field_raw, known_symbols))
        known_symbols.add(model_name)

    lines.append("")
    return "\n".join(lines)


def generate_ts_module(contract: dict[str, object]) -> str:
    enums_raw = contract.get("enums")
    models_raw = contract.get("models")
    if not isinstance(enums_raw, list) or not isinstance(models_raw, list):
        raise ValueError("ws_events.json must define 'enums' and 'models' lists")

    lines: list[str] = ['import { z } from "zod";']
    known_symbols: set[str] = set()

    for enum_entry in enums_raw:
        if not isinstance(enum_entry, dict):
            raise ValueError("Invalid enum descriptor")
        enum_name = enum_entry.get("name")
        source_key = enum_entry.get("source_key")
        if not isinstance(enum_name, str) or not isinstance(source_key, str):
            raise ValueError("Enum descriptor requires string 'name' and 'source_key'")
        values = extract_string_list(contract, source_key)
        quoted = ", ".join(f'"{val}"' for val in values)
        lines.append("")
        lines.append(f"export const {enum_name}Schema = z.enum([{quoted}]);")
        lines.append(f"export type {enum_name} = z.infer<typeof {enum_name}Schema>;")
        known_symbols.add(enum_name)

    for model_entry in models_raw:
        if not isinstance(model_entry, dict):
            raise ValueError("Invalid model descriptor")
        model_name = model_entry.get("name")
        fields_raw = model_entry.get("fields")
        if not isinstance(model_name, str) or not isinstance(fields_raw, list) or not fields_raw:
            raise ValueError("Model descriptor requires 'name' and non-empty 'fields'")

        lines.append("")
        lines.append(f"export const {model_name}Schema = z.strictObject({{")
        for field_raw in fields_raw:
            if not isinstance(field_raw, dict):
                raise ValueError(f"Invalid field descriptor in '{model_name}'")
            lines.append(render_ts_field(field_raw, known_symbols))
        lines.append("});")
        lines.append(f"export type {model_name} = z.infer<typeof {model_name}Schema>;")
        known_symbols.add(model_name)

    lines.append("")
    return "\n".join(lines)


def sync_contracts() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    contracts_dir = repo_root / "contracts"
    ws_events_path = contracts_dir / "ws_events.json"

    contract = load_json_object(ws_events_path)
    validate_ws_contract(contract)
    verify_optional_contracts(contracts_dir)

    py_target = repo_root / "core" / "src" / "gen" / "contracts.py"
    ts_target = repo_root / "web" / "src" / "gen" / "contracts.ts"

    py_target.parent.mkdir(parents=True, exist_ok=True)
    ts_target.parent.mkdir(parents=True, exist_ok=True)

    py_target.write_text(generate_python_module(contract), encoding="utf-8", newline="\n")
    ts_target.write_text(generate_ts_module(contract), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sync_contracts()
