#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    labels: str
    values: str
    parents: str | None
    color_field: str | None
    title: str | None
    output_format: typing.Literal["png", "svg", "html"] | None
    output_path: str | None
    theme: typing.Literal["plotly", "plotly_white", "plotly_dark", "seaborn"] | None
    width: float | None
    height: float | None
    color_scale: typing.Literal["Viridis", "Cividis", "Blues", "Greens", "Reds", "RdYlGn", "RdYlBu"] | None
    show_values: bool | None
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
import plotly.express as px
import base64
import os


async def main(params: Inputs, context: Context) -> Outputs:
    """Create treemap chart to visualize hierarchical data"""

    # Get parameters
    data = params["data"]
    labels_field = params["labels"]
    values_field = params["values"]
    parents_field = params.get("parents")
    color_field = params.get("color_field")
    title = params.get("title") or "Treemap Chart"
    output_format = params.get("output_format") or "html"
    output_path = params.get("output_path")
    theme = params.get("theme") or "plotly_white"
    width = params.get("width") or 800
    height = params.get("height") or 600
    color_scale = params.get("color_scale") or "Viridis"
    show_values = params.get("show_values") if params.get("show_values") is not None else True

    # Validate data
    if not data:
        raise ValueError("Data array is empty")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Validate fields
    if labels_field not in df.columns:
        raise ValueError(f"Labels field '{labels_field}' not found in data")
    if values_field not in df.columns:
        raise ValueError(f"Values field '{values_field}' not found in data")

    # Prepare treemap data
    labels = df[labels_field].tolist()
    values = df[values_field].tolist()

    # Handle parents (hierarchical structure)
    if parents_field and parents_field in df.columns:
        parents = df[parents_field].fillna("").tolist()
    else:
        # Flat treemap - all items are children of root
        parents = [""] * len(labels)

    # Handle color mapping
    if color_field and color_field in df.columns:
        color_values = df[color_field].tolist()
    else:
        color_values = values  # Use values for coloring

    # Create treemap
    if color_field and color_field in df.columns:
        fig = go.Figure(go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            marker=dict(
                colors=color_values,
                colorscale=color_scale,
                showscale=True
            ),
            text=[f"{label}<br>{val:,.0f}" if show_values else label for label, val in zip(labels, values)],
            textposition="middle center",
            hovertemplate='<b>%{label}</b><br>Value: %{value:,.0f}<br>Color: %{color:.2f}<extra></extra>'
        ))
    else:
        fig = go.Figure(go.Treemap(
            labels=labels,
            parents=parents,
            values=values,
            text=[f"{label}<br>{val:,.0f}" if show_values else label for label, val in zip(labels, values)],
            textposition="middle center",
            hovertemplate='<b>%{label}</b><br>Value: %{value:,.0f}<extra></extra>'
        ))

    # Update layout
    fig.update_layout(
        title=title,
        template=theme,
        width=width,
        height=height
    )

    # Generate output path
    if not output_path:
        output_dir = context.session_dir
        os.makedirs(output_dir, exist_ok=True)
        filename = f"treemap_chart.{output_format}"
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
    total_value = sum(values)
    metadata = {
        "chart_type": "treemap",
        "items": len(labels),
        "total_value": total_value,
        "has_hierarchy": parents_field is not None,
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
