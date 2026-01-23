#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    x: str
    series: list[dict]
    title: str | None
    dualAxis: bool | None
    leftAxisLabel: str | None
    rightAxisLabel: str | None
    outputFormat: typing.Literal["png", "svg", "html"] | None
    outputPath: str | None
    theme: typing.Literal["plotly", "plotly_white", "plotly_dark", "seaborn"] | None
    width: float | None
    height: float | None
class Outputs(typing.TypedDict):
    filePath: typing.NotRequired[str]
    success: typing.NotRequired[bool]
    metadata: typing.NotRequired[dict]
#endregion

from oocana import Context
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

async def main(params: Inputs, context: Context) -> Outputs:
    try:
        # Extract parameters
        data = params["data"]
        x_field = params["x"]
        series_config = params["series"]

        title = params.get("title") or "Combination Chart"
        dual_axis = params.get("dualAxis", False)
        left_axis_label = params.get("leftAxisLabel")
        right_axis_label = params.get("rightAxisLabel")
        output_format = params.get("outputFormat") or "html"
        output_path = params.get("outputPath")
        theme = params.get("theme") or "plotly_white"
        width = params.get("width") or 800
        height = params.get("height") or 600

        if not data:
            raise ValueError("Data cannot be empty")

        if not series_config or len(series_config) == 0:
            raise ValueError("At least one series must be specified")

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Verify X field exists
        if x_field not in df.columns:
            raise ValueError(f"X field '{x_field}' not found in data")

        # Verify all series fields exist
        for series in series_config:
            field = series.get("field")
            if not field:
                raise ValueError("Each series must have a 'field' property")
            if field not in df.columns:
                raise ValueError(f"Series field '{field}' not found in data")

        # Create figure with optional secondary axis
        if dual_axis:
            fig = make_subplots(specs=[[{"secondary_y": True}]])
        else:
            fig = go.Figure()

        # Add traces for each series
        for series in series_config:
            field = series["field"]
            chart_type = series.get("chartType", "line")
            y_axis = series.get("yAxis", "left")
            label = series.get("label", field)
            color = series.get("color")

            # Determine if using secondary axis
            use_secondary = dual_axis and y_axis == "right"

            # Create trace based on chart type
            if chart_type == "bar":
                trace = go.Bar(
                    x=df[x_field],
                    y=df[field],
                    name=label,
                    marker_color=color
                )
            elif chart_type == "line":
                trace = go.Scatter(
                    x=df[x_field],
                    y=df[field],
                    name=label,
                    mode='lines+markers',
                    line=dict(color=color) if color else None
                )
            elif chart_type == "area":
                trace = go.Scatter(
                    x=df[x_field],
                    y=df[field],
                    name=label,
                    mode='lines',
                    fill='tozeroy',
                    line=dict(color=color) if color else None
                )
            else:
                raise ValueError(f"Unsupported chart type: {chart_type}")

            # Add trace to figure
            if dual_axis:
                fig.add_trace(trace, secondary_y=use_secondary)
            else:
                fig.add_trace(trace)

        # Update layout
        if dual_axis:
            # Set axis labels for dual axis
            fig.update_yaxes(
                title_text=left_axis_label or "Value",
                secondary_y=False
            )
            fig.update_yaxes(
                title_text=right_axis_label or "Value",
                secondary_y=True
            )
        else:
            fig.update_yaxes(title_text=left_axis_label or "Value")

        fig.update_xaxes(title_text=x_field)

        fig.update_layout(
            title=title,
            template=theme,
            width=width,
            height=height,
            hovermode='x unified'
        )

        # Show preview
        fig.show()

        # Determine output path
        if not output_path:
            output_dir = context.session_dir
            filename = f"combo_chart.{output_format}"
            output_path = os.path.join(output_dir, filename)

        # Save chart
        if output_format == "html":
            fig.write_html(output_path)
        elif output_format == "png":
            fig.write_image(output_path, format="png")
        elif output_format == "svg":
            fig.write_image(output_path, format="svg")
        else:
            raise ValueError(f"Unsupported output format: {output_format}")

        # Count chart types
        chart_types = {}
        for series in series_config:
            chart_type = series.get("chartType", "line")
            chart_types[chart_type] = chart_types.get(chart_type, 0) + 1

        metadata = {
            "chartType": "combo",
            "series": len(series_config),
            "dataPoints": len(df),
            "dualAxis": dual_axis,
            "chartTypes": chart_types,
            "width": width,
            "height": height,
            "format": output_format
        }

        return {
            "filePath": output_path,
            "success": True,
            "metadata": metadata
        }

    except Exception as e:
        raise RuntimeError(f"Failed to create combination chart: {str(e)}")
