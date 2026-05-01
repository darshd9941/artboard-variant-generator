"""Core layout engine: takes layout rules (natural language) and artboard data, generates variant configurations."""

from typing import Any
from rules_parser import parse_layout_rules


def compute_new_dimensions(width: int, height: int, scale: float) -> tuple[int, int]:
    return int(width * scale), int(height * scale)


def adjust_padding(padding: dict[str, Any], scale: float) -> dict[str, Any]:
    return {k: int(v * scale) for k, v in padding.items()}


def apply_stack_columns(columns: int, gap: int, container_width: int) -> list[dict[str, Any]]:
    col_width = (container_width - gap * (columns - 1)) // columns
    return [{"x_offset": i * (col_width + gap), "width": col_width} for i in range(columns)]


def generate_variant_config(
    artboard: dict[str, Any],
    actions: list[dict[str, Any]],
    variant_name: str,
) -> dict[str, Any]:
    config: dict[str, Any] = {
        "name": variant_name,
        "base": artboard.get("name", "Untitled"),
        "width": artboard.get("width", 1440),
        "height": artboard.get("height", 900),
        "layers": [dict(layer) for layer in artboard.get("layers", [])],
        "padding": dict(artboard.get("padding", {"top": 24, "right": 24, "bottom": 24, "left": 24})),
        "actions_applied": [],
    }

    for action in actions:
        action_type = action.get("type")

        if action_type == "resize":
            scale = action.get("scale", 1.0)
            config["width"], config["height"] = compute_new_dimensions(
                config["width"], config["height"], scale
            )
            config["actions_applied"].append(f"resize:{scale}")

        elif action_type == "stack_columns":
            cols = action.get("columns", 2)
            gap = action.get("gap", 16)
            col_configs = apply_stack_columns(cols, gap, config["width"])
            for i, layer in enumerate(config["layers"]):
                if i < len(col_configs):
                    layer["x"] = col_configs[i]["x_offset"]
                    layer["width"] = col_configs[i]["width"]
            config["actions_applied"].append(f"stack_columns:{cols}")

        elif action_type == "reduce_padding":
            scale = action.get("scale", 0.5)
            config["padding"] = adjust_padding(config["padding"], scale)
            config["actions_applied"].append(f"reduce_padding:{scale}")

        elif action_type == "hide_element":
            target = action.get("target", "")
            config["layers"] = [
                layer for layer in config["layers"]
                if not _matches_target(layer, target)
            ]
            config["actions_applied"].append(f"hide:{target}")

        elif action_type == "show_element":
            target = action.get("target", "")
            for layer in config["layers"]:
                if _matches_target(layer, target):
                    layer["visible"] = True
            config["actions_applied"].append(f"show:{target}")

        elif action_type == "font_scale":
            factor = action.get("factor", 1.0)
            for layer in config["layers"]:
                if "font_size" in layer:
                    layer["font_size"] = int(layer["font_size"] * factor)
            config["actions_applied"].append(f"font_scale:{factor}")

        elif action_type == "reorder":
            target = action.get("target", "")
            direction = action.get("direction", "top")
            matched = [l for l in config["layers"] if _matches_target(l, target)]
            rest = [l for l in config["layers"] if not _matches_object(l, target)]
            if direction == "top":
                config["layers"] = matched + rest
            else:
                config["layers"] = rest + matched
            config["actions_applied"].append(f"reorder:{target}:{direction}")

    return config


def _matches_target(layer: dict[str, Any], target: str) -> bool:
    if not target:
        return False
    name = layer.get("name", "").lower()
    layer_type = layer.get("type", "").lower()
    target_lower = target.lower()
    return target_lower in name or target_lower in layer_type


def _matches_object(layer: dict[str, Any], target: str) -> bool:
    return _matches_target(layer, target)


def generate_variants_from_rules(
    artboard: dict[str, Any],
    rules_text: str,
    variant_names: list[str] | None = None,
) -> list[dict[str, Any]]:
    action_sets = parse_layout_rules(rules_text)

    if not action_sets:
        action_sets = [[]]

    if variant_names is None:
        variant_names = [f"{artboard.get('name', 'Artboard')}_variant_{i+1}" for i in range(len(action_sets))]

    while len(variant_names) < len(action_sets):
        variant_names.append(f"{artboard.get('name', 'Artboard')}_variant_{len(variant_names)+1}")

    return [
        generate_variant_config(artboard, actions, variant_names[i])
        for i, actions in enumerate(action_sets)
    ]
