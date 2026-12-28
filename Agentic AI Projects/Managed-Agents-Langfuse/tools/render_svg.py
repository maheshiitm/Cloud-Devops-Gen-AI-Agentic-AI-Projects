from pathlib import Path
from resvg_py import svg_to_bytes


def render_svg(svg: str, filename: str = "design.png") -> str:
    """Save original SVG and rendered PNG in the local sandbox folder."""
    output_dir = Path("sandbox")
    output_dir.mkdir(exist_ok=True)

    png_path = output_dir / filename
    svg_path = output_dir / Path(filename).with_suffix(".svg").name

    svg_path.write_text(svg, encoding="utf-8")
    png_path.write_bytes(svg_to_bytes(svg))

    print(f"SVG saved: {svg_path}")
    print(f"PNG saved: {png_path}")

    return str(png_path)