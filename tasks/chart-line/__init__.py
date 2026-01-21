#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    x: str
    y: str
    smooth: bool | None
    showPoints: bool | None
    fillArea: bool | None
    showTrend: bool | None
    lineWidth: float | None
    title: str | None
    xAxisLabel: str | None
    yAxisLabel: str | None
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
import numpy as np
from scipy import stats
import os
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Create line chart"""

    # Validate input
    data = params.get("data")
    if not data:
        raise ValueError("data parameter is required")

    x = params.get("x")
    if not x:
        raise ValueError("x parameter is required")

    y = params.get("y")
    if not y:
        raise ValueError("y parameter is required")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("data is empty")

    # Check if columns exist
    if x not in df.columns:
        raise ValueError(f"X field '{x}' not found in data")

    if y not in df.columns:
        raise ValueError(f"Y field '{y}' not found in data")

    # Sort by x-axis for proper line connection
    df = df.sort_values(x)

    # Create chart
    title = params.get("title") or ""
    fill_area = params.get("fillArea")

    # Determine markers mode
    show_points = params.get("showPoints")
    if show_points is None:
        show_points = True

    # Check if smooth curve requested
    smooth = params.get("smooth")

    if fill_area:
        # Use area chart
        fig = px.area(df, x=x, y=y, title=title)
    else:
        # Use line chart
        if smooth:
            fig = px.line(df, x=x, y=y, title=title, line_shape='spline')
        else:
            fig = px.line(df, x=x, y=y, title=title)

    # Update line width
    line_width = params.get("lineWidth") or 2
    fig.update_traces(line=dict(width=line_width))

    # Show/hide markers
    if show_points:
        fig.update_traces(mode='lines+markers')
    else:
        fig.update_traces(mode='lines')

    # Add trend line if requested
    show_trend = params.get("showTrend")
    if show_trend:
        # Calculate linear regression
        x_numeric = pd.to_numeric(df[x], errors='coerce')
        y_numeric = pd.to_numeric(df[y], errors='coerce')

        # Remove NaN values
        valid_mask = ~(x_numeric.isna() | y_numeric.isna())
        x_valid = x_numeric[valid_mask]
        y_valid = y_numeric[valid_mask]

        if len(x_valid) > 1:
            slope, intercept, r_value, p_value, std_err = stats.linregress(x_valid, y_valid)
            trend_line = slope * x_valid + intercept

            # Add trend line
            fig.add_trace(go.Scatter(
                x=df[x][valid_mask],
                y=trend_line,
                mode='lines',
                name='Trend',
                line=dict(dash='dash', color='red', width=2)
            ))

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
        height=height,
        xaxis_title=params.get("xAxisLabel"),
        yaxis_title=params.get("yAxisLabel")
    )

    # Output
    output_format = params.get("outputFormat") or "html"
    output_path = params.get("outputPath")

    if not output_path:
        filename = f"line_chart.{output_format}"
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

    # Calculate trend if applicable
    trend_info = None
    if show_trend and len(x_valid) > 1:
        direction = "up" if slope > 0 else "down" if slope < 0 else "flat"
        trend_info = {
            "slope": float(slope),
            "direction": direction,
            "r_squared": float(r_value ** 2)
        }

    metadata = {
        "chartType": "line",
        "series": 1,
        "dataPoints": len(df),
        "fileSize": file_size_str
    }

    if trend_info:
        metadata["trend"] = trend_info

    return {
        "filePath": output_path,
        "success": True,
        "metadata": metadata
    }
