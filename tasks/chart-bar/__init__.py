#region generated meta
import typing

class Inputs(typing.TypedDict, total=False):
    data: list[dict]
    category: str
    value: str
    orientation: str
    stacked: bool
    sortBy: str
    sortOrder: str
    topN: int
    showValues: bool
    title: str
    xAxisLabel: str
    yAxisLabel: str
    outputFormat: str
    outputPath: str
    theme: str
    width: int
    height: int

class Outputs(typing.TypedDict):
    filePath: str
    success: bool
    metadata: dict
#endregion

from oocana import Context
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Create bar chart"""

    # Validate input
    data = params.get("data")
    if not data:
        raise ValueError("data parameter is required")

    category = params.get("category")
    if not category:
        raise ValueError("category parameter is required")

    value = params.get("value")
    if not value:
        raise ValueError("value parameter is required")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("data is empty")

    # Check if columns exist
    if category not in df.columns:
        raise ValueError(f"Category field '{category}' not found in data")

    if value not in df.columns:
        raise ValueError(f"Value field '{value}' not found in data")

    # Sorting
    sort_by = params.get("sortBy") or "none"
    if sort_by != "none":
        sort_order = params.get("sortOrder") or "asc"
        ascending = sort_order == "asc"

        if sort_by == "value":
            df = df.sort_values(value, ascending=ascending)
        elif sort_by == "category":
            df = df.sort_values(category, ascending=ascending)

    # Top N filtering
    top_n = params.get("topN")
    if top_n is not None and top_n > 0:
        df = df.head(int(top_n))

    # Determine orientation
    orientation = params.get("orientation") or "vertical"

    # Create chart
    title = params.get("title") or ""

    if orientation == "horizontal":
        fig = px.bar(df, y=category, x=value, title=title, orientation='h')
    else:
        fig = px.bar(df, x=category, y=value, title=title)

    # Apply theme
    theme = params.get("theme") or "default"
    theme_map = {
        "default": "plotly_white",
        "dark": "plotly_dark",
        "light": "plotly_white"
    }
    fig.update_layout(template=theme_map.get(theme, "plotly_white"))

    # Show values on bars
    show_values = params.get("showValues")
    if show_values:
        if orientation == "horizontal":
            fig.update_traces(texttemplate='%{x}', textposition='outside')
        else:
            fig.update_traces(texttemplate='%{y}', textposition='outside')

    # Update layout
    width = params.get("width") or 800
    height = params.get("height") or 600

    fig.update_layout(
        width=width,
        height=height,
        xaxis_title=params.get("xAxisLabel"),
        yaxis_title=params.get("yAxisLabel")
    )

    # Output
    output_format = params.get("outputFormat") or "html"
    output_path = params.get("outputPath")

    if not output_path:
        filename = f"bar_chart.{output_format}"
        output_path = os.path.join(context.session_dir, filename)

    # Ensure directory exists
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    # Save chart
    if output_format == "html":
        fig.write_html(output_path)
    elif output_format == "png":
        fig.write_image(output_path, format="png")
    elif output_format == "svg":
        fig.write_image(output_path, format="svg")
    else:
        raise ValueError(f"Unsupported output format: {output_format}")

    # Show preview
    if output_format == "html":
        context.preview({"type": "iframe", "data": output_path})
    elif output_format in ["png", "svg"]:
        context.preview({"type": "image", "data": output_path})

    # Get file size
    file_size = os.path.getsize(output_path)
    file_size_str = f"{file_size / 1024:.1f} KB" if file_size < 1024 * 1024 else f"{file_size / (1024 * 1024):.1f} MB"

    return {
        "filePath": output_path,
        "success": True,
        "metadata": {
            "chartType": "horizontal_bar" if orientation == "horizontal" else "bar",
            "orientation": orientation,
            "categories": len(df),
            "dataPoints": len(df),
            "fileSize": file_size_str
        }
    }
