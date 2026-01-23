#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    x: str
    y: list[str]
    title: str | None
    stacked: bool | None
    normalized: bool | None
    smooth: bool | None
    opacity: float | None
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
import plotly.express as px
import plotly.graph_objects as go
import os

async def main(params: Inputs, context: Context) -> Outputs:
    try:
        # Extract parameters
        data = params["data"]
        x_field = params["x"]
        y_fields = params["y"]

        title = params.get("title") or "Area Chart"
        stacked = params.get("stacked", False)
        normalized = params.get("normalized", False)
        smooth = params.get("smooth", False)
        opacity = params.get("opacity", 0.6)
        output_format = params.get("outputFormat") or "html"
        output_path = params.get("outputPath")
        theme = params.get("theme") or "plotly_white"
        width = params.get("width") or 800
        height = params.get("height") or 600

        if not data:
            raise ValueError("Data cannot be empty")

        if not y_fields or len(y_fields) == 0:
            raise ValueError("At least one Y field must be specified")

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Verify X field exists
        if x_field not in df.columns:
            raise ValueError(f"X field '{x_field}' not found in data")

        # Verify all Y fields exist
        for y_field in y_fields:
            if y_field not in df.columns:
                raise ValueError(f"Y field '{y_field}' not found in data")

        # Create figure
        fig = go.Figure()

        # Determine groupnorm for normalized stacked area
        groupnorm = "percent" if normalized else None

        # Determine line shape
        line_shape = "spline" if smooth else "linear"

        # Add traces for each Y field
        for y_field in y_fields:
            if stacked:
                fig.add_trace(go.Scatter(
                    x=df[x_field],
                    y=df[y_field],
                    name=y_field,
                    mode='lines',
                    line=dict(width=0.5, shape=line_shape),
                    stackgroup='one',
                    groupnorm=groupnorm,
                    fillcolor=None,  # Auto color
                    opacity=opacity
                ))
            else:
                fig.add_trace(go.Scatter(
                    x=df[x_field],
                    y=df[y_field],
                    name=y_field,
                    mode='lines',
                    line=dict(shape=line_shape),
                    fill='tonexty' if y_fields.index(y_field) > 0 else 'tozeroy',
                    opacity=opacity
                ))

        # Update layout
        yaxis_title = "Percentage (%)" if normalized else "Value"

        fig.update_layout(
            title=title,
            xaxis_title=x_field,
            yaxis_title=yaxis_title,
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
            filename = f"area_chart.{output_format}"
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

        metadata = {
            "chartType": "area",
            "series": len(y_fields),
            "dataPoints": len(df),
            "stacked": stacked,
            "normalized": normalized,
            "smooth": smooth,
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
        raise RuntimeError(f"Failed to create area chart: {str(e)}")
