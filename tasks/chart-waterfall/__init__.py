#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    category: str
    value: str
    measure_type: str | None
    title: str | None
    x_axis_label: str | None
    y_axis_label: str | None
    show_connector: bool | None
    show_total: bool | None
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
    """Create waterfall chart to visualize cumulative changes"""

    # Get parameters
    data = params["data"]
    category_field = params["category"]
    value_field = params["value"]
    measure_type_field = params.get("measure_type")
    title = params.get("title") or "Waterfall Chart"
    x_label = params.get("x_axis_label") or ""
    y_label = params.get("y_axis_label") or ""
    output_format = params.get("output_format") or "html"
    output_path = params.get("output_path")
    theme = params.get("theme") or "plotly_white"
    width = params.get("width") or 800
    height = params.get("height") or 600
    show_connector = params.get("show_connector") if params.get("show_connector") is not None else True
    show_total = params.get("show_total") if params.get("show_total") is not None else True

    # Validate data
    if not data:
        raise ValueError("Data array is empty")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Validate fields
    if category_field not in df.columns:
        raise ValueError(f"Category field '{category_field}' not found in data")
    if value_field not in df.columns:
        raise ValueError(f"Value field '{value_field}' not found in data")

    # Prepare waterfall data
    categories = df[category_field].tolist()
    values = df[value_field].tolist()

    # Determine measure types
    if measure_type_field and measure_type_field in df.columns:
        measures = df[measure_type_field].tolist()
    else:
        # Auto-detect: last item as total, others as relative
        measures = ["relative"] * len(values)
        if show_total and len(measures) > 0:
            measures[-1] = "total"

    # Calculate cumulative values for positioning
    cumulative = 0
    y_values = []
    base_values = []
    text_values = []

    for i, (val, measure) in enumerate(zip(values, measures)):
        if measure == "total":
            y_values.append(cumulative)
            base_values.append(0)
            text_values.append(f"{cumulative:,.0f}")
        elif measure == "absolute":
            y_values.append(val)
            base_values.append(0)
            text_values.append(f"{val:,.0f}")
            cumulative = val
        else:  # relative
            if val >= 0:
                y_values.append(val)
                base_values.append(cumulative)
                text_values.append(f"+{val:,.0f}")
            else:
                y_values.append(-val)
                base_values.append(cumulative + val)
                text_values.append(f"{val:,.0f}")
            cumulative += val

    # Create waterfall chart
    fig = go.Figure()

    # Add waterfall bars
    colors = []
    for i, (val, measure) in enumerate(zip(values, measures)):
        if measure == "total":
            colors.append("#2E86AB")  # Blue for total
        elif val >= 0:
            colors.append("#06A77D")  # Green for increase
        else:
            colors.append("#D62246")  # Red for decrease

    fig.add_trace(go.Waterfall(
        name="",
        orientation="v",
        measure=measures,
        x=categories,
        y=values,
        text=text_values,
        textposition="outside",
        connector={"line": {"color": "rgb(63, 63, 63)", "width": 2}} if show_connector else {"visible": False},
        increasing={"marker": {"color": "#06A77D"}},
        decreasing={"marker": {"color": "#D62246"}},
        totals={"marker": {"color": "#2E86AB"}}
    ))

    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        template=theme,
        width=width,
        height=height,
        showlegend=False,
        hovermode="x unified"
    )

    # Generate output path
    if not output_path:
        output_dir = context.session_dir
        os.makedirs(output_dir, exist_ok=True)
        filename = f"waterfall_chart.{output_format}"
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
    metadata = {
        "chart_type": "waterfall",
        "categories": len(categories),
        "total_change": cumulative,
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
