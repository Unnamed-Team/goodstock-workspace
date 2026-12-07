from __future__ import annotations

import json
import sys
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
        "SHELF_REPLENISH",
        "HUMAN_ADJUSTMENT",
        "PHANTOM_INJECTED",
        "ITEM_MISPLACED",
        "MISPLACED_RECOVERED",
    ],
    "assignment_statuses": ["IDLE", "DISPATCHED", "RESTOCKING"],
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
        "MISPLACED_STOCK_DETECTED",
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
        "CATALOG_UPDATED",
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

FIELD_TECH_SPECS: Final[dict[str, str]] = {
    "x": "axis:X; unit:meters",
    "y": "axis:Y; unit:meters",
    "z": "axis:Z; unit:meters",
    "label": "token:display_label",
    "scene_id": "id:3d_scene_identifier",
    "spz_asset_url": "uri:scene_asset_endpoint",
    "backroom_origin": "ref:BackroomOrigin; 3d_spawn_anchor",
    "cameras": "list:CameraAnchor",
    "bays": "list:BayAnchor",
    "camera_id": "id:camera_sensor_id",
    "position": "ref:Vec3; world_coordinates",
    "look_at": "ref:Vec3; target_coordinates",
    "reference_frame_url": "uri:camera_reference_frame",
    "bay_id": "id:shelf_bay_identifier",
    "aisle": "loc:aisle_zone_label",
    "sku_ids": "list:ProductSpec.sku_id",
    "bounds_min": "ref:Vec3; aabb_min",
    "bounds_max": "ref:Vec3; aabb_max",
    "camera_focus": "ref:Vec3; bay_focus_point",
    "route_waypoints": "list:Vec3; backroom_to_bay_path",
    "sku_id": "id:catalog_sku_identifier",
    "name": "str:product_name",
    "brand": "str:product_brand",
    "category": "str:taxonomy_category",
    "price_clp": "unit:CLP; unit_retail_price",
    "unit_margin_clp": "unit:CLP; unit_gross_margin",
    "shelf_capacity": "unit:units; max_visible_shelf_capacity",
    "initial_stock": "unit:units; initial_seed_stock",
    "aisle_distance_m": "unit:meters; distance_from_backroom",
    "restock_seconds": "unit:seconds; nominal_service_time",
    "hourly_velocity": "unit:units/hour; demand_rate",
    "substitute_sku_ids": "list:ProductSpec.sku_id; fallback_substitutes",
    "image_slug": "slug:asset_identifier",
    "image_url": "uri:product_image_url",
    "trigger_sku_id": "ref:ProductSpec.sku_id; causal_trigger",
    "dependent_sku_id": "ref:ProductSpec.sku_id; causal_dependent",
    "drop_probability": "prob:[0.0,1.0]; conditional_basket_drop",
    "rationale": "str:causal_rule_rationale",
    "store_id": "id:store_identifier",
    "store_name": "str:store_display_name",
    "currency": "iso4217:CLP",
    "reconciliation_window_seconds": "unit:seconds; removal_expiration_window",
    "low_confidence_threshold": "prob:[0.0,1.0]; vision_review_cutoff",
    "products": "list:ProductSpec",
    "causal_links": "list:CausalLink",
    "scenario_id": "enum:ScenarioId",
    "erp_stock": "unit:units; erp_ledger_stock",
    "accounting_stock": "unit:units; internal_accounting_stock",
    "observed_shelf_stock": "unit:units; vision_observed_shelf_stock",
    "pending_removals": "unit:units; unpurchased_cart_units",
    "active_cart_qty": "unit:units; active_shopper_cart_units",
    "misplaced_qty": "unit:units; dispersed_wrong_location_units",
    "backroom_stock": "unit:units; backroom_reserve_stock",
    "active_reservations": "unit:units; ecommerce_reserved_stock",
    "available_online": "unit:units; online_sellable_stock",
    "estimated_cart_stock": "unit:units; particle_filter_cart_estimate",
    "stockout_probability": "prob:[0.0,1.0]; stockout_risk",
    "updated_at_ms": "epoch_ms; last_state_update",
    "task_id": "id:task_identifier",
    "product_name": "str:product_display_name",
    "priority_rank": "rank:1_based_urgency_order",
    "urgency": "enum:UrgencyLevel",
    "units_to_restock": "unit:units; capped_missing_shelf_units",
    "store_total_stock": "unit:units; invariant:shelf+pending+backroom",
    "assignment_status": "enum:AssignmentStatus",
    "dispatched_at_ms": "nullable; epoch_ms; worker_dispatch_timestamp",
    "direct_loss_clp": "unit:CLP; direct_stockout_risk_loss",
    "cascade_loss_clp": "unit:CLP; dependent_basket_cascade_loss",
    "total_cbar_clp": "unit:CLP; direct+cascade_risk_loss",
    "affected_companion_skus": "list:ProductSpec.sku_id",
    "transport_weight": "weight:[0.0,1.0]; sinkhorn_allocation_share",
    "alert_id": "id:reconciliation_alert_identifier",
    "alert_kind": "enum:AlertKind",
    "status": "enum:status_code",
    "quantity": "unit:units; event_or_line_quantity",
    "confidence": "prob:[0.0,1.0]; detection_confidence",
    "message": "str:operational_message",
    "created_at_ms": "epoch_ms; created_timestamp",
    "resolved_at_ms": "nullable; epoch_ms; resolved_timestamp",
    "resolution_note": "nullable; str:reviewer_note",
    "erp_blind_stockouts": "count:blind_stockout_incidents",
    "erp_lost_revenue_clp": "unit:CLP; unprevented_erp_loss",
    "goodstock_rescued_sales": "count:rescued_checkouts",
    "goodstock_rescued_revenue_clp": "unit:CLP; preserved_revenue",
    "prevented_online_oversells": "count:blocked_oversells",
    "completed_restocks": "count:full_shelf_replenishments",
    "engine_latency_ms": "unit:ms; optimizer_tick_latency",
    "original_sku_id": "ref:ProductSpec.sku_id; out_of_stock_sku",
    "substitute_sku_id": "ref:ProductSpec.sku_id; proposed_substitute",
    "substitute_name": "str:substitute_display_name",
    "original_price_clp": "unit:CLP; original_unit_price",
    "discounted_price_clp": "unit:CLP; discounted_unit_price",
    "discount_pct": "unit:percent; discount_rate",
    "reason": "str:recommendation_reason",
    "source": "enum:RescueSource",
    "latency_ms": "unit:ms; rescue_agent_latency",
    "event_id": "id:idempotent_event_key",
    "event_type": "enum:EventType",
    "reservation_id": "nullable; id:order_reservation_key",
    "cart_id": "nullable; id:shopper_cart_identifier",
    "drop_id": "nullable; id:misplaced_drop_identifier",
    "found_zone_id": "nullable; id:misplaced_zone_identifier",
    "found_label": "nullable; str:misplaced_zone_label",
    "shopper_slot": "index:shopper_agent_slot",
    "phase": "enum:shopper_lifecycle_phase",
    "max_capacity": "unit:units; cart_unit_limit",
    "total_units": "unit:units; current_cart_unit_count",
    "target_sku_id": "nullable; ref:ProductSpec.sku_id",
    "target_position": "nullable; ref:Vec3; navigation_target",
    "home_bay_id": "id:shelf_bay_identifier",
    "active_carts": "list:ActiveShopperCart",
    "misplaced_items": "list:MisplacedItem",
    "timestamp_ms": "nullable; epoch_ms; client_event_timestamp",
    "items": "list:CartLineItem",
    "requested_qty": "unit:units; requested_line_qty",
    "reserved_qty": "unit:units; reserved_line_qty",
    "rescue_offer": "nullable; ref:RescueOffer",
    "order_id": "id:order_identifier",
    "approved": "bool:all_items_reserved",
    "results": "list:CheckoutLineResult",
    "inventory_seq": "monotonic:scenario_sequence",
    "action": "enum:HumanResolutionAction",
    "note": "str:resolution_note",
    "kind": "enum:ws_inbound_command",
    "last_seq": "monotonic:client_last_seen_seq",
    "event": "nullable; ref:StoreEventPayload",
    "frame_type": "enum:WsFrameType",
    "seq": "monotonic:scenario_sequence",
    "sent_at_ms": "epoch_ms; server_emit_timestamp",
    "inventory": "list:SkuInventoryState",
    "tasks": "list:RestockTask",
    "alerts": "list:ReconciliationAlert",
    "metrics": "ref:ABMetrics",
    "ack_event_id": "nullable; id:acknowledged_event_id",
}


def resolve_field_description(
    field: dict[str, object],
    base_py_type: str,
    nullable: bool,
) -> str:
    explicit = field.get("description")
    if isinstance(explicit, str) and explicit.strip():
        return explicit.strip()
    field_name = str(field.get("name", ""))
    if field_name in FIELD_TECH_SPECS:
        return FIELD_TECH_SPECS[field_name]
    prefix = "nullable; " if nullable else ""
    return f"{prefix}type:{base_py_type}"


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
    tech_desc = resolve_field_description(field, base_py_type, nullable)

    field_args: list[str] = []
    if has_default:
        if default_val is None:
            field_args.append("default=None")
        elif isinstance(default_val, str):
            field_args.append(f'default="{default_val}"')
        elif isinstance(default_val, bool):
            field_args.append(f"default={'True' if default_val else 'False'}")
        else:
            field_args.append(f"default={format_py_num(default_val, prim_kind)}")
    if ge_val is not None:
        field_args.append(f"ge={format_py_num(ge_val, prim_kind)}")
    if le_val is not None:
        field_args.append(f"le={format_py_num(le_val, prim_kind)}")
    escaped_desc = tech_desc.replace('"', '\\"')
    field_args.append(f'description="{escaped_desc}"')

    single_line = f"    {field_name}: {full_py_type} = Field({', '.join(field_args)})"
    if len(single_line) <= 100:
        return single_line

    wrapped = [f"    {field_name}: {full_py_type} = Field("]
    for arg in field_args:
        wrapped.append(f"        {arg},")
    wrapped.append("    )")
    return "\n".join(wrapped)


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
        lines.append("    model_config = ConfigDict(")
        lines.append('        extra="forbid",')
        lines.append(f'        json_schema_extra={{"description": "contract:{model_name}"}},')
        lines.append("    )")
        lines.append("")
        for field_raw in fields_raw:
            if not isinstance(field_raw, dict):
                raise ValueError(f"Invalid field descriptor in '{model_name}'")
            lines.append(render_python_field(field_raw, known_symbols))
        known_symbols.add(model_name)

    lines.append("")
    return "\n".join(lines)


def _collect_schema_refs(node: object, out: set[str]) -> None:
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/components/schemas/"):
            out.add(ref.rsplit("/", 1)[-1])
        for val in node.values():
            _collect_schema_refs(val, out)
    elif isinstance(node, list):
        for item in node:
            _collect_schema_refs(item, out)


def _schema_to_ts(
    schema: object,
    indent: int = 0,
    all_props_required: bool = False,
) -> str:
    if not isinstance(schema, dict):
        return "unknown"
    ref = schema.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/components/schemas/"):
        name = ref.rsplit("/", 1)[-1]
        return f'components["schemas"][{json.dumps(name)}]'
    if "const" in schema:
        return json.dumps(schema["const"])
    enum_vals = schema.get("enum")
    if isinstance(enum_vals, list) and enum_vals:
        return " | ".join(json.dumps(val) for val in enum_vals)
    any_of = schema.get("anyOf") or schema.get("oneOf")
    if isinstance(any_of, list) and any_of:
        unique_parts = list(
            dict.fromkeys(
                _schema_to_ts(sub, indent, all_props_required) for sub in any_of
            )
        )
        return " | ".join(unique_parts)
    all_of = schema.get("allOf")
    if isinstance(all_of, list) and all_of:
        unique_parts = list(
            dict.fromkeys(
                _schema_to_ts(sub, indent, all_props_required) for sub in all_of
            )
        )
        return " & ".join(unique_parts)

    schema_type = schema.get("type")
    if schema_type == "string":
        return "string"
    if schema_type in ("integer", "number"):
        return "number"
    if schema_type == "boolean":
        return "boolean"
    if schema_type == "null":
        return "null"
    if schema_type == "array":
        elem = _schema_to_ts(schema.get("items"), indent, all_props_required)
        if "|" in elem or "&" in elem:
            return f"({elem})[]"
        return f"{elem}[]"
    if schema_type == "object" or "properties" in schema or "additionalProperties" in schema:
        props = schema.get("properties")
        addl = schema.get("additionalProperties")
        required_raw = schema.get("required")
        required_keys = set(required_raw) if isinstance(required_raw, list) else set()
        if isinstance(props, dict) and props:
            pad = " " * (indent + 2)
            close_pad = " " * indent
            lines: list[str] = ["{"]
            for prop_name, prop_schema in props.items():
                is_req = all_props_required or prop_name in required_keys
                opt = "" if is_req else "?"
                prop_ts = _schema_to_ts(prop_schema, indent + 2, all_props_required)
                lines.append(f"{pad}{json.dumps(prop_name)}{opt}: {prop_ts};")
            lines.append(f"{close_pad}}}")
            return "\n".join(lines)
        if isinstance(addl, dict):
            val_ts = _schema_to_ts(addl, indent, all_props_required)
            return f"Record<string, {val_ts}>"
        return "Record<string, unknown>"
    return "unknown"


def _render_operation_params(params: list[object], indent: int) -> str:
    by_loc: dict[str, list[tuple[str, bool, str]]] = {
        "query": [],
        "header": [],
        "path": [],
    }
    for param in params:
        if not isinstance(param, dict):
            continue
        loc = str(param.get("in", ""))
        name = str(param.get("name", ""))
        required = bool(param.get("required", False))
        schema_ts = _schema_to_ts(param.get("schema"), indent + 4)
        if loc in by_loc and name:
            by_loc[loc].append((name, required, schema_ts))

    pad = " " * (indent + 2)
    inner_pad = " " * (indent + 4)
    close_pad = " " * indent
    lines: list[str] = ["{"]
    for loc in ("query", "header", "path"):
        entries = by_loc[loc]
        if not entries:
            lines.append(f"{pad}{loc}?: never;")
            continue
        all_optional = all(not req for _, req, _ in entries)
        loc_opt = "?" if all_optional else ""
        lines.append(f"{pad}{loc}{loc_opt}: {{")
        for name, req, schema_ts in entries:
            opt = "" if req else "?"
            lines.append(f"{inner_pad}{json.dumps(name)}{opt}: {schema_ts};")
        lines.append(f"{pad}}};")
    lines.append(f"{pad}cookie?: never;")
    lines.append(f"{close_pad}}}")
    return "\n".join(lines)


def _render_media_content(node: object, indent: int) -> str | None:
    if not isinstance(node, dict):
        return None
    content = node.get("content")
    if not isinstance(content, dict) or not content:
        return None
    pad = " " * (indent + 2)
    inner_pad = " " * (indent + 4)
    close_pad = " " * indent
    lines: list[str] = ["{", f"{pad}content: {{"]
    for media_type, media_obj in content.items():
        schema_obj = media_obj.get("schema") if isinstance(media_obj, dict) else None
        schema_ts = _schema_to_ts(schema_obj, indent + 4)
        lines.append(f"{inner_pad}{json.dumps(media_type)}: {schema_ts};")
    lines.append(f"{pad}}};")
    lines.append(f"{close_pad}}}")
    return "\n".join(lines)


def generate_openapi_ts_module(spec: dict[str, object]) -> str:
    schemas_raw = spec.get("components", {})
    schemas = schemas_raw.get("schemas", {}) if isinstance(schemas_raw, dict) else {}
    paths_raw = spec.get("paths", {})

    request_schemas: set[str] = {"WsInboundTelemetry"}
    if isinstance(paths_raw, dict):
        for methods in paths_raw.values():
            if not isinstance(methods, dict):
                continue
            for op_obj in methods.values():
                if isinstance(op_obj, dict) and "requestBody" in op_obj:
                    _collect_schema_refs(op_obj["requestBody"], request_schemas)
    if isinstance(schemas, dict):
        expanded = True
        while expanded:
            expanded = False
            for name in list(request_schemas):
                sub = schemas.get(name)
                before = len(request_schemas)
                _collect_schema_refs(sub, request_schemas)
                if len(request_schemas) > before:
                    expanded = True

    lines: list[str] = ["export type components = {", "  schemas: {"]
    if isinstance(schemas, dict):
        for schema_name, schema_obj in sorted(schemas.items()):
            rendered = _schema_to_ts(
                schema_obj,
                4,
                all_props_required=schema_name not in request_schemas,
            )
            lines.append(f"    {schema_name}: {rendered};")
    lines.extend(["  };", "};", ""])

    op_blocks: list[str] = ["export type operations = {"]
    path_blocks: list[str] = ["export type paths = {"]

    if isinstance(paths_raw, dict):
        for path_str, methods in paths_raw.items():
            if not isinstance(methods, dict):
                continue
            path_blocks.append(f"  {json.dumps(path_str)}: {{")
            for method_name, op_obj in methods.items():
                if not isinstance(op_obj, dict):
                    continue
                m_lower = str(method_name).lower()
                op_id = str(op_obj.get("operationId") or f"{m_lower}_{path_str}")
                path_blocks.append(f"    {m_lower}: operations[{json.dumps(op_id)}];")

                params_raw = op_obj.get("parameters", [])
                params_ts = _render_operation_params(
                    params_raw if isinstance(params_raw, list) else [],
                    4,
                )
                req_body_ts = _render_media_content(op_obj.get("requestBody"), 4)
                responses_raw = op_obj.get("responses", {})

                op_blocks.append(f"  {op_id}: {{")
                op_blocks.append(f"    parameters: {params_ts};")
                if req_body_ts is not None:
                    op_blocks.append(f"    requestBody: {req_body_ts};")
                else:
                    op_blocks.append("    requestBody?: never;")
                op_blocks.append("    responses: {")
                if isinstance(responses_raw, dict):
                    for status_key, resp_obj in responses_raw.items():
                        resp_ts = _render_media_content(resp_obj, 6)
                        status_lit = (
                            str(status_key)
                            if str(status_key).isdigit()
                            else json.dumps(str(status_key))
                        )
                        if resp_ts is not None:
                            op_blocks.append(f"      {status_lit}: {resp_ts};")
                        else:
                            op_blocks.append(f"      {status_lit}: {{ content?: never }};")
                op_blocks.append("    };")
                op_blocks.append("  };")
            path_blocks.append("  };")

    op_blocks.append("};")
    path_blocks.append("};")

    lines.extend(path_blocks)
    lines.append("")
    lines.extend(op_blocks)
    lines.append("")
    return "\n".join(lines)


def export_and_verify_openapi(repo_root: Path, contract: dict[str, object]) -> None:
    core_dir = repo_root / "core"
    if str(core_dir) not in sys.path:
        sys.path.insert(0, str(core_dir))

    try:
        from src.api.http_app import create_app
    except ModuleNotFoundError:
        return

    app = create_app()
    spec = app.openapi()

    paths = spec.get("paths", {})
    live_ops: set[tuple[str, str]] = set()
    if isinstance(paths, dict):
        for path, methods in paths.items():
            if isinstance(methods, dict):
                for method in methods:
                    live_ops.add((str(method).upper(), str(path)))

    rest_raw = contract.get("rest_endpoints")
    if not isinstance(rest_raw, list):
        raise ValueError("ws_events.json must define 'rest_endpoints'")
    contract_ops: set[tuple[str, str]] = set()
    for ep in rest_raw:
        if isinstance(ep, dict):
            contract_ops.add((str(ep.get("method", "")).upper(), str(ep.get("path", ""))))

    if live_ops != contract_ops:
        missing_in_contract = sorted(live_ops - contract_ops)
        extra_in_contract = sorted(contract_ops - live_ops)
        raise ValueError(
            "ws_events.json rest_endpoints out of sync with FastAPI OpenAPI: "
            f"missing={missing_in_contract}, extra={extra_in_contract}"
        )

    openapi_target = repo_root / "contracts" / "openapi.json"
    openapi_target.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8", newline="\n")

    openapi_dts_target = repo_root / "web" / "src" / "gen" / "openapi.d.ts"
    openapi_dts_target.parent.mkdir(parents=True, exist_ok=True)
    openapi_dts_target.write_text(
        generate_openapi_ts_module(spec),
        encoding="utf-8",
        newline="\n",
    )


def sync_contracts() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    contracts_dir = repo_root / "contracts"
    ws_events_path = contracts_dir / "ws_events.json"

    contract = load_json_object(ws_events_path)
    validate_ws_contract(contract)
    verify_optional_contracts(contracts_dir)

    py_target = repo_root / "core" / "src" / "gen" / "contracts.py"
    legacy_ts_target = repo_root / "web" / "src" / "gen" / "contracts.ts"

    py_target.parent.mkdir(parents=True, exist_ok=True)
    py_target.write_text(generate_python_module(contract), encoding="utf-8", newline="\n")
    if legacy_ts_target.exists():
        legacy_ts_target.unlink()
    export_and_verify_openapi(repo_root, contract)


if __name__ == "__main__":
    sync_contracts()
