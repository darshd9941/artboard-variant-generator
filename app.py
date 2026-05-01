"""Streamlit web app for entering layout rules and previewing generated artboard variants."""

import json
import os

import streamlit as st
from dotenv import load_dotenv

from variant_generator import get_sample_artboards, create_custom_artboard, generate_batch_variants, export_variant_summary
from layout_engine import generate_variants_from_rules

load_dotenv()

st.set_page_config(
    page_title="Artboard Variant Generator",
    page_icon="🎨",
    layout="wide",
)

st.title("🎨 Artboard Variant Generator")
st.markdown("Enter natural language layout rules and generate responsive artboard variants instantly.")

SAMPLE_ARTBOARDS = get_sample_artboards()


def render_artboard_preview(artboard: dict, variant: dict = None):
    display = variant if variant else artboard
    width = display.get("width", 390)
    height = display.get("height", 844)

    max_display_w = 300
    scale_factor = max_display_w / width if width > 0 else 1
    display_h = int(height * scale_factor)

    st.markdown(f"**{display.get('name', 'Artboard')}** ({width}x{height})")

    canvas_html = f'<div style="width:{max_display_w}px;height:{display_h}px;border:1px solid #ccc;border-radius:8px;background:#f5f5f5;position:relative;overflow:hidden;">'

    for layer in display.get("layers", []):
        if not layer.get("visible", True):
            continue
        lx = int(layer.get("x", 0) * scale_factor)
        ly = int(layer.get("y", 0) * scale_factor)
        lw = int(layer.get("width", 50) * scale_factor)
        lh = int(layer.get("height", 20) * scale_factor)
        color = _layer_color(layer.get("type", ""))
        opacity = "0.7" if layer.get("type") == "image" else "0.5"
        canvas_html += f'<div style="position:absolute;left:{lx}px;top:{ly}px;width:{lw}px;height:{lh}px;background:{color};opacity:{opacity};border-radius:4px;font-size:9px;color:#333;padding:2px;overflow:hidden;">{layer.get("name", "")}</div>'

    canvas_html += "</div>"
    st.markdown(canvas_html, unsafe_allow_html=True)


def _layer_color(layer_type: str) -> str:
    colors = {
        "text": "#4A90D9",
        "button": "#E67E22",
        "image": "#27AE60",
        "input": "#9B59B6",
        "rectangle": "#BDC3C7",
    }
    return colors.get(layer_type, "#BDC3C7")


st.sidebar.header("Configuration")

artboard_source = st.sidebar.radio("Artboard Source", ["Sample Artboards", "Custom Artboard"])

selected_artboard = None

if artboard_source == "Sample Artboards":
    selected_key = st.sidebar.selectbox("Select Sample Artboard", list(SAMPLE_ARTBOARDS.keys()))
    selected_artboard = SAMPLE_ARTBOARDS[selected_key]
else:
    st.sidebar.subheader("Custom Artboard")
    custom_name = st.sidebar.text_input("Name", "Custom Artboard")
    custom_width = st.sidebar.number_input("Width", value=1440, min_value=100, max_value=4000)
    custom_height = st.sidebar.number_input("Height", value=900, min_value=100, max_value=4000)
    custom_layers_raw = st.sidebar.text_area(
        "Layers (JSON)",
        '[\n  {"name": "Header", "type": "rectangle", "x": 0, "y": 0, "width': 'width": 1440, "height": 80},\n  {"name": "Title", "type": "text", "x": 100, "y": 150, "width": 400, "height": 48, "font_size": 36}\n]',
        height=150,
    )
    try:
        custom_layers = json.loads(custom_layers_raw)
    except json.JSONDecodeError:
        custom_layers = [{"name": "Header", "type": "rectangle", "x": 0, "y": 0, "width": custom_width, "height": 80}]
        st.sidebar.warning("Invalid JSON — using default layers")

    selected_artboard = create_custom_artboard(custom_name, custom_width, custom_height, custom_layers)

if selected_artboard:
    st.subheader("Base Artboard")
    render_artboard_preview(selected_artboard)

    st.divider()

    st.subheader("Layout Rules")
    rules_text = st.text_area(
        "Enter natural language rules (one variant per paragraph):",
        height=150,
        placeholder="e.g. Make it mobile — stack columns to 1, reduce padding by 50%, hide the footer\n\nCreate a tablet variant — resize to 70%, show sidebar, 2-column grid",
    )

    if st.button("Generate Variants", type="primary"):
        if rules_text.strip():
            variants = generate_variants_from_rules(selected_artboard, rules_text)

            if variants:
                st.subheader(f"Generated {len(variants)} Variant(s)")
                for variant in variants:
                    with st.expander(f"📱 {variant['name']}", expanded=True):
                        col1, col2 = st.columns([1, 1])
                        with col1:
                            render_artboard_preview(selected_artboard, variant)
                        with col2:
                            st.code(export_variant_summary(variant), language=None)
            else:
                st.warning("No variants were generated. Try different rules.")
        else:
            st.warning("Please enter layout rules first.")

    st.divider()

    with st.expander("Batch Generate (All Sample Artboards)"):
        batch_rules = st.text_area(
            "Enter rules to apply to all sample artboards:",
            height=100,
            placeholder="e.g. Mobile: stack to 1 column, reduce padding 50%",
            key="batch_rules",
        )
        if st.button("Generate Batch Variants"):
            if batch_rules.strip():
                results = generate_batch_variants(SAMPLE_ARTBOARDS, batch_rules)
                for artboard_key, variants in results.items():
                    st.markdown(f"### {SAMPLE_ARTBOARDS[artboard_key]['name']}")
                    for variant in variants:
                        st.code(export_variant_summary(variant), language=None)
            else:
                st.warning("Enter rules first.")

st.sidebar.divider()
st.sidebar.markdown("---")
st.sidebar.markdown("Built with Streamlit | [GitHub](https://github.com/darshd9941/artboard-variant-generator)")
