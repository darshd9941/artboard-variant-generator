"""Variant generator: create N artboard configurations with rearranged layers based on layout rules."""

from typing import Any
from layout_engine import generate_variants_from_rules


SAMPLE_ARTBOARDS: dict[str, dict[str, Any]] = {
    "desktop_landing": {
        "name": "Desktop Landing",
        "width": 1440,
        "height": 900,
        "padding": {"top": 48, "right": 80, "bottom": 48, "left": 80},
        "layers": [
            {"name": "Header", "type": "rectangle", "x": 0, "y": 0, "width": 1440, "height": 80, "font_size": 16, "visible": True},
            {"name": "Hero Title", "type": "text", "x": 120, "y": 140, "width": 600, "height": 64, "font_size": 48, "visible": True},
            {"name": "Hero Subtitle", "type": "text", "x": 120, "y": 220, "width": 500, "height": 32, "font_size": 20, "visible": True},
            {"name": "CTA Button", "type": "button", "x": 120, "y": 290, "width": 200, "height": 56, "font_size": 18, "visible": True},
            {"name": "Hero Image", "type": "image", "x": 780, "y": 120, "width": 540, "height": 400, "visible": True},
            {"name": "Feature 1", "type": "rectangle", "x": 120, "y": 500, "width": 400, "height": 200, "font_size": 14, "visible": True},
            {"name": "Feature 2", "type": "rectangle", "x": 520, "y": 500, "width": 400, "height": 200, "font_size": 14, "visible": True},
            {"name": "Feature 3", "type": "rectangle", "x": 920, "y": 500, "width": 400, "height": 200, "font_size": 14, "visible": True},
            {"name": "Footer", "type": "rectangle", "x": 0, "y": 800, "width": 1440, "height": 100, "font_size": 12, "visible": True},
        ],
    },
    "mobile_app": {
        "name": "Mobile App Screen",
        "width": 390,
        "height": 844,
        "padding": {"top": 16, "right": 16, "bottom": 16, "left": 16},
        "layers": [
            {"name": "Status Bar", "type": "rectangle", "x": 0, "y": 0, "width": 390, "height": 44, "font_size": 12, "visible": True},
            {"name": "Nav Bar", "type": "rectangle", "x": 0, "y": 44, "width": 390, "height": 56, "font_size": 16, "visible": True},
            {"name": "Search Input", "type": "input", "x": 16, "y": 116, "width": 358, "height": 44, "font_size": 14, "visible": True},
            {"name": "Card 1", "type": "rectangle", "x": 16, "y": 180, "width": 358, "height": 120, "font_size": 14, "visible": True},
            {"name": "Card 2", "type": "rectangle", "x": 16, "y": 316, "width": 358, "height": 120, "font_size": 14, "visible": True},
            {"name": "Card 3", "type": "rectangle", "x": 16, "y": 452, "width": 358, "height": 120, "font_size": 14, "visible": True},
            {"name": "Bottom Nav", "type": "rectangle", "x": 0, "y": 780, "width": 390, "height": 64, "font_size": 12, "visible": True},
        ],
    },
    "tablet_dashboard": {
        "name": "Tablet Dashboard",
        "width": 1024,
        "height": 768,
        "padding": {"top": 32, "right": 48, "bottom": 32, "left": 48},
        "layers": [
            {"name": "Sidebar", "type": "rectangle", "x": 0, "y": 0, "width": 240, "height": 768, "font_size": 14, "visible": True},
            {"name": "Top Bar", "type": "rectangle", "x": 240, "y": 0, "width": 784, "height": 64, "font_size": 16, "visible": True},
            {"name": "Chart 1", "type": "rectangle", "x": 272, "y": 96, "width": 360, "height": 260, "font_size": 14, "visible": True},
            {"name": "Chart 2", "type": "rectangle", "x": 652, "y": 96, "width": 360, "height": 260, "font_size": 14, "visible": True},
            {"name": "Table", "type": "rectangle", "x": 272, "y": 388, "width": 740, "height": 340, "font_size": 13, "visible": True},
            {"name": "Logo", "type": "image", "x": 48, "y": 24, "width": 144, "height": 40, "visible": True},
        ],
    },
}


def get_sample_artboards() -> dict[str, dict[str, Any]]:
    return SAMPLE_ARTBOARDS


def create_custom_artboard(
    name: str,
    width: int,
    height: int,
    layers: list[dict[str, Any]],
    padding: dict[str, int] | None = None,
) -> dict[str, Any]:
    return {
        "name": name,
        "width": width,
        "height": height,
        "padding": padding or {"top": 24, "right": 24, "bottom": 24, "left": 24},
        "layers": layers,
    }


def generate_batch_variants(
    artboards: dict[str, dict[str, Any]],
    rules_text: str,
) -> dict[str, list[dict[str, Any]]]:
    results: dict[str, list[dict[str, Any]]] = {}
    for key, artboard in artboards.items():
        results[key] = generate_variants_from_rules(artboard, rules_text)
    return results


def export_variant_summary(variant: dict[str, Any]) -> str:
    lines = [
        f"Variant: {variant['name']}",
        f"Base: {variant['base']}",
        f"Size: {variant['width']}x{variant['height']}",
        f"Layers: {len(variant['layers'])}",
        f"Padding: {variant['padding']}",
        f"Actions: {', '.join(variant['actions_applied'])}",
        "",
        "Layers:",
    ]
    for layer in variant["layers"]:
        vis = "visible" if layer.get("visible", True) else "hidden"
        lines.append(f"  - {layer['name']} ({layer['type']}) {layer.get('width', '?')}x{layer.get('height', '?')} [{vis}]")
    return "\n".join(lines)
