#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    chartType: typing.Literal["auto", "bar", "line", "pie", "scatter", "heatmap", "box", "area"] | None
    x: str | None
    y: str | None
    series: str | None
    title: str | None
    xAxisLabel: str | None
    yAxisLabel: str | None
    interactive: bool | None
    showLegend: bool | None
    showGrid: bool | None
    outputFormat: typing.Literal["png", "svg", "html", "json"] | None
    outputPath: str | None
    width: float | None
    height: float | None
    theme: typing.Literal["default", "dark", "light", "colorful"] | None
class Outputs(typing.TypedDict):
    chartType: typing.NotRequired[str]
    filePath: typing.NotRequired[str]
    success: typing.NotRequired[bool]
    recommendation: typing.NotRequired[str]
    metadata: typing.NotRequired[dict]
#endregion

from oocana import Context
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from pathlib import Path


def is_time_series(df: pd.DataFrame, field: str) -> bool:
    """Check if field is time series data"""
    if field not in df.columns:
        return False
    try:
        pd.to_datetime(df[field])
        return True
    except:
        return False


def is_categorical(df: pd.DataFrame, field: str) -> bool:
    """Check if field is categorical"""
    if field not in df.columns:
        return False
    return df[field].dtype == 'object' or df[field].nunique() / len(df) < 0.5


def is_numerical(df: pd.DataFrame, field: str) -> bool:
    """Check if field is numerical"""
    if field not in df.columns:
        return False
    return pd.api.types.is_numeric_dtype(df[field])


def sum_approximately_100(df: pd.DataFrame, field: str) -> bool:
    """Check if values sum to approximately 100 (percentage data)"""
    if field not in df.columns:
        return False
    total = df[field].sum()
    return 95 <= total <= 105


def recommend_chart_type(df: pd.DataFrame, x: str, y: str) -> dict:
    """Recommend chart type based on data characteristics"""

    if not x and not y:
        return {"type": "bar", "reason": "No axes specified, defaulting to bar chart"}

    # Time series data → line chart
    if x and is_time_series(df, x):
        return {"type": "line", "reason": "Detected time series data, recommended line chart for trend visualization"}

    # Categorical + Numerical → bar chart
    if x and y and is_categorical(df, x) and is_numerical(df, y):
        return {"type": "bar", "reason": "Categorical vs numerical comparison, recommended bar chart"}

    # Percentage data → pie chart
    if y and sum_approximately_100(df, y):
        return {"type": "pie", "reason": "Detected percentage/proportion data, recommended pie chart"}

    # Two numerical variables → scatter plot
    if x and y and is_numerical(df, x) and is_numerical(df, y):
        return {"type": "scatter", "reason": "Two numerical variables detected, recommended scatter plot for correlation analysis"}

    # Default: bar chart
    return {"type": "bar", "reason": "General data visualization"}


def create_chart(df: pd.DataFrame, chart_type: str, params: Inputs) -> go.Figure:
    """Create chart based on type"""

    x = params.get("x")
    y = params.get("y")
    title = params.get("title") or ""

    # Auto-select columns if not specified
    if not x or not y:
        numerical_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

        # Prefer categorical for x-axis, numerical for y-axis
        if not x:
            x = categorical_cols[0] if categorical_cols else (numerical_cols[0] if numerical_cols else df.columns[0])
        if not y:
            y = numerical_cols[0] if numerical_cols else df.columns[1] if len(df.columns) > 1 else df.columns[0]

    # For charts that use all columns, filter to numerical only
    if chart_type in ["bar", "line", "area", "scatter"]:
        # Get color parameter if specified
        color = params.get("series")

        if chart_type == "bar":
            fig = px.bar(df, x=x, y=y, title=title, color=color)
        elif chart_type == "line":
            fig = px.line(df, x=x, y=y, title=title, color=color)
        elif chart_type == "area":
            fig = px.area(df, x=x, y=y, title=title, color=color)
        elif chart_type == "scatter":
            fig = px.scatter(df, x=x, y=y, title=title, color=color)
        else:
            fig = px.bar(df, x=x, y=y, title=title, color=color)
    elif chart_type == "pie":
        fig = px.pie(df, names=x, values=y, title=title)
    else:
        # Default to bar chart
        fig = px.bar(df, x=x, y=y, title=title)

    return fig


def apply_theme(fig: go.Figure, theme: str) -> None:
    """Apply theme to figure"""
    theme_map = {
        "default": "plotly_white",
        "dark": "plotly_dark",
        "light": "plotly_white",
        "colorful": "seaborn"
    }
    template = theme_map.get(theme, "plotly_white")
    fig.update_layout(template=template)


async def main(params: Inputs, context: Context) -> Outputs:
    """Main entry point for chart generator"""

    # Validate input
    data = params.get("data")
    if not data:
        raise ValueError("data parameter is required")

    if not isinstance(data, list):
        raise ValueError("data must be an array of objects")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    if df.empty:
        raise ValueError("data is empty")

    # Determine chart type
    chart_type = params.get("chartType") or "auto"
    x = params.get("x")
    y = params.get("y")

    recommendation = ""
    if chart_type == "auto":
        result = recommend_chart_type(df, x, y)
        chart_type = result["type"]
        recommendation = result["reason"]
    else:
        recommendation = f"User specified chart type: {chart_type}"

    # Create chart
    fig = create_chart(df, chart_type, params)

    # Apply theme
    theme = params.get("theme") or "default"
    apply_theme(fig, theme)

    # Update layout
    width = params.get("width") or 800
    height = params.get("height") or 600
    show_legend = params.get("showLegend")
    if show_legend is not None:
        show_legend = show_legend
    else:
        show_legend = True

    fig.update_layout(
        width=width,
        height=height,
        showlegend=show_legend,
        xaxis_title=params.get("xAxisLabel"),
        yaxis_title=params.get("yAxisLabel")
    )

    # Show grid
    show_grid = params.get("showGrid")
    if show_grid is not None:
        if not show_grid:
            fig.update_xaxes(showgrid=False)
            fig.update_yaxes(showgrid=False)

    # Output
    output_format = params.get("outputFormat") or "html"
    output_path = params.get("outputPath")

    if not output_path:
        # Auto-generate path
        filename = f"chart_{chart_type}.{output_format}"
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
    elif output_format == "json":
        with open(output_path, "w") as f:
            f.write(fig.to_json())
    else:
        raise ValueError(f"Unsupported output format: {output_format}")

    # Show preview for HTML
    if output_format == "html":
        context.preview({"type": "iframe", "data": output_path})
    elif output_format in ["png", "svg"]:
        context.preview({"type": "image", "data": output_path})

    # Get file size
    file_size = os.path.getsize(output_path)
    file_size_str = f"{file_size / 1024:.1f} KB" if file_size < 1024 * 1024 else f"{file_size / (1024 * 1024):.1f} MB"

    return {
        "chartType": chart_type,
        "filePath": output_path,
        "success": True,
        "recommendation": recommendation,
        "metadata": {
            "width": width,
            "height": height,
            "format": output_format,
            "fileSize": file_size_str,
            "dataPoints": len(df)
        }
    }
