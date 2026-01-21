#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    category: str
    value: str
    chartType: typing.Literal["pie", "donut"] | None
    innerRadius: float | None
    showPercentage: bool | None
    showValues: bool | None
    minSlicePercent: float | None
    title: str | None
    outputFormat: typing.Literal["png", "svg", "html"] | None
    outputPath: str | None
    theme: typing.Literal["default", "dark", "light"] | None
    width: float | None
    height: float | None
class Outputs(typing.TypedDict):
    filePath: typing.NotRequired[str]
    success: typing.NotRequired[bool]
    metadata: typing.NotRequired[dict]
#endregion

from oocana import Context
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Create pie chart"""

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

    # Calculate total and percentages
    total = df[value].sum()
    df['percentage'] = (df[value] / total) * 100

    # Handle small slices
    min_slice_percent = params.get("minSlicePercent") or 1
    if min_slice_percent > 0:
        # Separate large and small slices
        large_slices = df[df['percentage'] >= min_slice_percent]
        small_slices = df[df['percentage'] < min_slice_percent]

        if not small_slices.empty:
            # Create "Others" category
            others_value = small_slices[value].sum()
            others_row = {
                category: "Others",
                value: others_value,
                'percentage': (others_value / total) * 100
            }
            df = pd.concat([large_slices, pd.DataFrame([others_row])], ignore_index=True)

    # Determine chart type
    chart_type = params.get("chartType") or "pie"

    # Create chart
    title_text = params.get("title") or ""

    # Determine text to show
    show_percentage = params.get("showPercentage")
    show_values = params.get("showValues")

    if show_percentage is None:
        show_percentage = True

    if show_percentage and show_values:
        texttemplate = "%{label}<br>%{value}<br>%{percent}"
    elif show_percentage:
        texttemplate = "%{label}<br>%{percent}"
    elif show_values:
        texttemplate = "%{label}<br>%{value}"
    else:
        texttemplate = "%{label}"

    if chart_type == "donut":
        # Create donut chart
        inner_radius = params.get("innerRadius") or 0.5
        fig = go.Figure(data=[go.Pie(
            labels=df[category],
            values=df[value],
            hole=inner_radius,
            texttemplate=texttemplate
        )])
    else:
        # Create pie chart
        fig = px.pie(df, names=category, values=value, title=title_text)
        fig.update_traces(texttemplate=texttemplate)

    # Update layout with title
    fig.update_layout(title=title_text)

    # Apply theme
    theme = params.get("theme") or "default"
    theme_map = {
        "default": "plotly_white",
        "dark": "plotly_dark",
        "light": "plotly_white"
    }
    fig.update_layout(template=theme_map.get(theme, "plotly_white"))

    # Update layout
    width = params.get("width") or 800
    height = params.get("height") or 600

    fig.update_layout(
        width=width,
        height=height
    )

    # Output
    output_format = params.get("outputFormat") or "html"
    output_path = params.get("outputPath")

    if not output_path:
        filename = f"pie_chart.{output_format}"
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

    # Find largest slice
    largest_idx = df[value].idxmax()
    largest_slice = {
        "category": str(df.loc[largest_idx, category]),
        "value": float(df.loc[largest_idx, value]),
        "percentage": float(df.loc[largest_idx, 'percentage'])
    }

    return {
        "filePath": output_path,
        "success": True,
        "metadata": {
            "chartType": chart_type,
            "slices": len(df),
            "total": float(total),
            "largestSlice": largest_slice,
            "fileSize": file_size_str
        }
    }
