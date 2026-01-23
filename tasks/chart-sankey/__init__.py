#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    source: str
    target: str
    value: str | None
    color_field: str | None
    title: str | None
    node_thickness: float | None
    node_pad: float | None
    output_format: typing.Literal["png", "svg", "html"] | None
    output_path: str | None
    theme: typing.Literal["plotly", "plotly_white", "plotly_dark", "seaborn"] | None
    width: float | None
    height: float | None
class Outputs(typing.TypedDict):
    file_path: typing.NotRequired[str]
    base64: typing.NotRequired[str]
    html: typing.NotRequired[str]
    success: typing.NotRequired[bool]
    metadata: typing.NotRequired[dict]
#endregion

from oocana import Context
import pandas as pd
import plotly.graph_objects as go
import base64
import os


async def main(params: Inputs, context: Context) -> Outputs:
    """Create Sankey diagram to visualize flow relationships"""

    # Get parameters
    data = params["data"]
    source_field = params["source"]
    target_field = params["target"]
    value_field = params.get("value")
    color_field = params.get("color_field")
    title = params.get("title") or "Sankey Diagram"
    output_format = params.get("output_format") or "html"
    output_path = params.get("output_path")
    theme = params.get("theme") or "plotly_white"
    width = params.get("width") or 1000
    height = params.get("height") or 600
    node_thickness = params.get("node_thickness") or 20
    node_pad = params.get("node_pad") or 15

    # Validate data
    if not data:
        raise ValueError("Data array is empty")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Validate fields
    if source_field not in df.columns:
        raise ValueError(f"Source field '{source_field}' not found in data")
    if target_field not in df.columns:
        raise ValueError(f"Target field '{target_field}' not found in data")

    # Handle value field - use count if not specified
    if value_field:
        if value_field not in df.columns:
            raise ValueError(f"Value field '{value_field}' not found in data")
        values_data = df[value_field].tolist()
    else:
        # Use count (1 for each link) if value field not specified
        values_data = [1] * len(df)

    # Create node labels (unique list of all sources and targets)
    all_nodes = list(set(df[source_field].tolist() + df[target_field].tolist()))
    node_dict = {node: idx for idx, node in enumerate(all_nodes)}

    # Map sources and targets to node indices
    sources = [node_dict[source] for source in df[source_field]]
    targets = [node_dict[target] for target in df[target_field]]
    values = values_data

    # Handle link colors
    if color_field and color_field in df.columns:
        link_colors = df[color_field].tolist()
    else:
        # Default: semi-transparent based on value
        link_colors = ['rgba(100, 149, 237, 0.4)'] * len(values)

    # Create Sankey diagram
    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=node_pad,
            thickness=node_thickness,
            line=dict(color="black", width=0.5),
            label=all_nodes,
            color="lightblue"
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color=link_colors,
            hovertemplate='%{source.label} → %{target.label}<br>Value: %{value:,.0f}<extra></extra>'
        )
    )])

    # Update layout
    fig.update_layout(
        title=title,
        template=theme,
        width=width,
        height=height,
        font=dict(size=10)
    )

    # Generate output path
    if not output_path:
        output_dir = context.session_dir
        os.makedirs(output_dir, exist_ok=True)
        filename = f"sankey_diagram.{output_format}"
        output_path = os.path.join(output_dir, filename)
    else:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Save chart
    base64_data = ""
    html_content = ""

    if output_format == "html":
        fig.write_html(output_path)
        with open(output_path, "r", encoding="utf-8") as f:
            html_content = f.read()
    elif output_format in ["png", "svg"]:
        fig.write_image(output_path, format=output_format)
        with open(output_path, "rb") as f:
            base64_data = base64.b64encode(f.read()).decode()

    # Show preview
    fig.show()

    # Prepare metadata
    total_flow = sum(values)
    metadata = {
        "chart_type": "sankey",
        "nodes": len(all_nodes),
        "links": len(values),
        "total_flow": total_flow,
        "width": width,
        "height": height,
        "format": output_format,
        "theme": theme
    }

    return {
        "file_path": output_path,
        "base64": base64_data,
        "html": html_content,
        "success": True,
        "metadata": metadata
    }
