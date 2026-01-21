#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    categories: list[str] | None
    values: list[str]
    series_field: str | None
    title: str | None
    fill_area: bool | None
    range_max: float | None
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
    """Create radar chart for multi-dimensional comparison"""

    # Get parameters
    data = params["data"]
    categories = params.get("categories")
    value_fields = params["values"]
    series_field = params.get("series_field")
    title = params.get("title") or "Radar Chart"
    output_format = params.get("output_format") or "html"
    output_path = params.get("output_path")
    theme = params.get("theme") or "plotly_white"
    width = params.get("width") or 800
    height = params.get("height") or 600
    fill_area = params.get("fill_area") if params.get("fill_area") is not None else True
    range_max = params.get("range_max")

    # Validate data
    if not data:
        raise ValueError("Data array is empty")
    if not value_fields:
        raise ValueError("Value fields are required")

    # Convert to DataFrame
    df = pd.DataFrame(data)

    # Validate value fields
    for field in value_fields:
        if field not in df.columns:
            raise ValueError(f"Value field '{field}' not found in data")

    # Create figure
    fig = go.Figure()

    # Determine categories (dimensions)
    if not categories:
        categories = value_fields

    # Determine how to plot
    if series_field and series_field in df.columns:
        # Multiple series grouped by series_field
        for series_name in df[series_field].unique():
            series_data = df[df[series_field] == series_name]
            values = [series_data[field].mean() for field in value_fields]

            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself' if fill_area else 'none',
                name=str(series_name)
            ))
    else:
        # Single series or multiple rows as separate series
        if len(df) == 1:
            # Single data point
            values = [df[field].iloc[0] for field in value_fields]
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself' if fill_area else 'none',
                name='Data'
            ))
        else:
            # Multiple rows, each as a series
            for idx, row in df.iterrows():
                values = [row[field] for field in value_fields]
                series_name = row.get('name', f"Series {idx + 1}")

                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself' if fill_area else 'none',
                    name=str(series_name)
                ))

    # Calculate range if not specified
    if range_max is None:
        all_values = df[value_fields].values.flatten()
        range_max = float(all_values.max() * 1.1)  # 10% padding

    # Update layout
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, range_max]
            )
        ),
        title=title,
        template=theme,
        width=width,
        height=height,
        showlegend=True
    )

    # Generate output path
    if not output_path:
        output_dir = context.session_dir
        os.makedirs(output_dir, exist_ok=True)
        filename = f"radar_chart.{output_format}"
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
        "chart_type": "radar",
        "dimensions": len(categories),
        "series": len(fig.data),
        "width": width,
        "height": height,
        "format": output_format,
        "theme": theme,
        "range_max": range_max
    }

    return {
        "file_path": output_path,
        "base64": base64_data,
        "html": html_content,
        "success": True,
        "metadata": metadata
    }
