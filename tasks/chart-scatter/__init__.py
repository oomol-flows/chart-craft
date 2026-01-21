#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    x: str
    y: str
    size: str | None
    color: str | None
    showTrendLine: bool | None
    showCorrelation: bool | None
    pointSize: float | None
    pointOpacity: float | None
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
from scipy import stats
import os
from pathlib import Path


async def main(params: Inputs, context: Context) -> Outputs:
    """Create scatter chart"""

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

    # Get optional fields
    size_field = params.get("size")
    color_field = params.get("color")

    # Validate optional fields
    if size_field and size_field not in df.columns:
        raise ValueError(f"Size field '{size_field}' not found in data")

    if color_field and color_field not in df.columns:
        raise ValueError(f"Color field '{color_field}' not found in data")

    # Create chart
    title = params.get("title") or ""

    # Determine chart type based on size field
    if size_field:
        # Bubble chart
        fig = px.scatter(df, x=x, y=y, size=size_field, color=color_field, title=title)
    else:
        # Scatter plot
        fig = px.scatter(df, x=x, y=y, color=color_field, title=title)

    # Update marker properties
    point_size = params.get("pointSize") or 8
    point_opacity = params.get("pointOpacity")
    if point_opacity is None:
        point_opacity = 0.7

    if not size_field:
        # Only set size if not a bubble chart
        fig.update_traces(marker=dict(size=point_size, opacity=point_opacity))
    else:
        fig.update_traces(marker=dict(opacity=point_opacity))

    # Calculate correlation if requested
    correlation_info = None
    show_correlation = params.get("showCorrelation")

    if show_correlation:
        x_numeric = pd.to_numeric(df[x], errors='coerce')
        y_numeric = pd.to_numeric(df[y], errors='coerce')

        # Remove NaN values
        valid_mask = ~(x_numeric.isna() | y_numeric.isna())
        x_valid = x_numeric[valid_mask]
        y_valid = y_numeric[valid_mask]

        if len(x_valid) > 1:
            correlation, p_value = stats.pearsonr(x_valid, y_valid)

            # Determine correlation strength
            abs_corr = abs(correlation)
            if abs_corr >= 0.7:
                strength = "strong"
            elif abs_corr >= 0.4:
                strength = "moderate"
            elif abs_corr >= 0.2:
                strength = "weak"
            else:
                strength = "none"

            correlation_info = {
                "coefficient": float(correlation),
                "pValue": float(p_value),
                "strength": strength
            }

            # Add correlation to title
            if title:
                title = f"{title} (r = {correlation:.3f})"
            else:
                title = f"Correlation: r = {correlation:.3f}"

            fig.update_layout(title=title)

    # Add trend line if requested
    show_trend = params.get("showTrendLine")
    if show_trend:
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
                x=x_valid,
                y=trend_line,
                mode='lines',
                name='Trend Line',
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
        filename = f"scatter_chart.{output_format}"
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

    # Determine chart type
    chart_type_str = "bubble" if size_field else "scatter"

    # Build metadata
    metadata = {
        "chartType": chart_type_str,
        "dataPoints": len(df),
        "fileSize": file_size_str
    }

    if color_field:
        metadata["groups"] = int(df[color_field].nunique())

    if correlation_info:
        metadata["correlation"] = correlation_info

    return {
        "filePath": output_path,
        "success": True,
        "metadata": metadata
    }
