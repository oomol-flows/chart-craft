#region generated meta
import typing
class Inputs(typing.TypedDict):
    value: float
    min_value: float | None
    max_value: float | None
    target_value: float | None
    title: str | None
    unit: str | None
    gauge_type: typing.Literal["indicator", "angular", "bullet"] | None
    color_ranges: list[dict] | None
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
import plotly.graph_objects as go
import base64
import os


async def main(params: Inputs, context: Context) -> Outputs:
    """Create gauge chart to display single KPI or metric"""

    # Get parameters
    value = params["value"]
    min_value = params.get("min_value") if params.get("min_value") is not None else 0
    max_value = params.get("max_value") if params.get("max_value") is not None else 100
    target_value = params.get("target_value")
    title = params.get("title") or "Gauge Chart"
    unit = params.get("unit") or ""
    gauge_type = params.get("gauge_type") or "angular"
    color_ranges = params.get("color_ranges")
    output_format = params.get("output_format") or "html"
    output_path = params.get("output_path")
    theme = params.get("theme") or "plotly_white"
    width = params.get("width") or 600
    height = params.get("height") or 400

    # Validate value range
    if value < min_value or value > max_value:
        raise ValueError(f"Value {value} is outside the range [{min_value}, {max_value}]")

    # Default color ranges if not specified
    if not color_ranges:
        range_size = max_value - min_value
        color_ranges = [
            {"from": min_value, "to": min_value + range_size * 0.33, "color": "#06A77D"},  # Green
            {"from": min_value + range_size * 0.33, "to": min_value + range_size * 0.66, "color": "#F9C74F"},  # Yellow
            {"from": min_value + range_size * 0.66, "to": max_value, "color": "#D62246"}  # Red
        ]

    # Create gauge based on type
    if gauge_type == "indicator":
        # Number indicator with delta
        fig = go.Figure(go.Indicator(
            mode="number+delta" if target_value is not None else "number",
            value=value,
            delta={'reference': target_value} if target_value is not None else None,
            title={'text': title},
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'suffix': f" {unit}" if unit else ""}
        ))

    elif gauge_type == "bullet":
        # Bullet gauge (horizontal bar)
        fig = go.Figure(go.Indicator(
            mode="number+gauge+delta" if target_value is not None else "number+gauge",
            value=value,
            delta={'reference': target_value} if target_value is not None else None,
            title={'text': title},
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'suffix': f" {unit}" if unit else ""},
            gauge={
                'shape': "bullet",
                'axis': {'range': [min_value, max_value]},
                'threshold': {
                    'line': {'color': "red", 'width': 2},
                    'thickness': 0.75,
                    'value': target_value
                } if target_value is not None else None,
                'steps': [
                    {'range': [r['from'], r['to']], 'color': r['color']}
                    for r in color_ranges
                ],
                'bar': {'color': "darkblue"}
            }
        ))

    else:  # angular (default)
        # Angular gauge (circular)
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta" if target_value is not None else "gauge+number",
            value=value,
            delta={'reference': target_value} if target_value is not None else None,
            title={'text': title},
            domain={'x': [0, 1], 'y': [0, 1]},
            number={'suffix': f" {unit}" if unit else ""},
            gauge={
                'axis': {'range': [min_value, max_value]},
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': target_value
                } if target_value is not None else None,
                'steps': [
                    {'range': [r['from'], r['to']], 'color': r['color']}
                    for r in color_ranges
                ],
                'bar': {'color': "darkblue"}
            }
        ))

    # Update layout
    fig.update_layout(
        template=theme,
        width=width,
        height=height,
        font={'size': 16}
    )

    # Generate output path
    if not output_path:
        output_dir = context.session_dir
        os.makedirs(output_dir, exist_ok=True)
        filename = f"gauge_chart.{output_format}"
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

    # Calculate percentage
    percentage = ((value - min_value) / (max_value - min_value)) * 100

    # Prepare metadata
    metadata = {
        "chart_type": "gauge",
        "gauge_type": gauge_type,
        "value": value,
        "min_value": min_value,
        "max_value": max_value,
        "target_value": target_value,
        "percentage": round(percentage, 2),
        "unit": unit,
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
