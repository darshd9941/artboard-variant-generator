# Smart Artboard Variant Generator

Generate responsive artboard variants from natural language layout rules.

## Problem

Designers repeatedly create the same responsive variants (mobile, tablet, desktop) by hand — stacking columns, reducing padding, hiding elements, resizing fonts. This is tedious, error-prone, and scales poorly across large design systems.

## Solution

Describe what you want in plain English. The engine parses your rules and generates complete artboard configurations with rearranged layers, adjusted spacing, and visibility changes — instantly.

### Example Rules

```
Make it mobile — stack columns to 1, reduce padding by 50%, hide the footer

Create a tablet variant — resize to 70%, 2-column grid for features, compact spacing

Desktop compact mode — reduce padding 40%, smaller fonts, hide sidebar
```

### Supported Actions

| Action | Example Phrases |
|---|---|
| **Resize** | `resize to 50%`, `scale down`, `make smaller` |
| **Stack columns** | `stack to 1 column`, `2-column grid`, `split into columns` |
| **Adjust padding** | `reduce padding`, `tighter spacing`, `compact layout` |
| **Hide elements** | `hide footer`, `remove sidebar`, `drop nav bar` |
| **Show elements** | `show sidebar`, `include logo`, `restore header` |
| **Font scaling** | `smaller text`, `scale font 80%`, `reduce font size` |
| **Reorder layers** | `move header to top`, `bring CTA to front` |

## Installation

```bash
git clone https://github.com/darshd9941/artboard-variant-generator.git
cd artboard-variant-generator
pip install -r requirements.txt
```

## Usage

### Web App

```bash
streamlit run app.py
```

Open http://8501 to use the interactive interface.

### Python API

```python
from variant_generator import SAMPLE_ARTBOARDS, create_custom_artboard
from layout_engine import generate_variants_from_rules

artboard = SAMPLE_ARTBOARDS["desktop_landing"]
rules = """
Mobile variant — stack to 1 column, reduce padding 50%, hide footer and sidebar
Tablet variant — 2 columns, resize to 70%, compact spacing
"""

variants = generate_variants_from_rules(artboard, rules)
for v in variants:
    print(f"{v['name']}: {v['width']}x{v['height']}, layers: {len(v['layers'])}")
```

### Custom Artboards

```python
from variant_generator import create_custom_artboard
from layout_engine import generate_variants_from_rules

artboard = create_custom_artboard(
    name="My Screen",
    width=1440,
    height=900,
    layers=[
        {"name": "Header", "type": "rectangle", "x": 0, "y": 0, "width": 1440, "height": 80},
        {"name": "Content", "type": "rectangle", "x": 100, "y": 120, "width": 1240, "height": 600},
    ],
)

variants = generate_variants_from_rules(artboard, "Mobile: 1 column, compact padding")
```

## Project Structure

```
artboard-variant-generator/
├── app.py                  # Streamlit web interface
├── layout_engine.py        # Core engine: rules → variant configs
├── variant_generator.py    # Batch generation + sample data
├── rules_parser.py         # Natural language → structured actions
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
├── LICENSE                 # MIT License
└── README.md               # This file
```

## License

MIT License — Copyright (c) 2026 darshd9941
