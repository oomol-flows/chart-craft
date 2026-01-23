#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    xAxis: str
    yAxis: str
    value: str | None
    title: str | None
    colorScale: typing.Literal["sequential", "diverging", "categorical"] | None
    colorScheme: typing.Literal["Blues", "Reds", "Greens", "Viridis", "RdBu", "RdYlGn"] | None
    showValues: bool | None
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
        x_axis = params["xAxis"]
        y_axis = params["yAxis"]
        value_field = params.get("value")

        title = params.get("title") or "Heatmap"
        color_scale = params.get("colorScale") or "sequential"
        color_scheme = params.get("colorScheme") or "Blues"
        show_values = params.get("showValues") or False
        output_format = params.get("outputFormat") or "html"
        output_path = params.get("outputPath")
        theme = params.get("theme") or "plotly_white"
        width = params.get("width") or 800
        height = params.get("height") or 600

        if not data:
            raise ValueError("Data cannot be empty")

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Verify required fields exist
        if x_axis not in df.columns:
            raise ValueError(f"X-axis field '{x_axis}' not found in data")
        if y_axis not in df.columns:
            raise ValueError(f"Y-axis field '{y_axis}' not found in data")

        # Auto-select value field if not specified
        if not value_field:
            # Find first numeric column that's not x or y axis
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            available_cols = [col for col in numeric_cols if col not in [x_axis, y_axis]]
            if not available_cols:
                raise ValueError("No numeric value field found in data (excluding axis fields)")
            value_field = available_cols[0]
        elif value_field not in df.columns:
            raise ValueError(f"Value field '{value_field}' not found in data")

        # Create pivot table for heatmap
        pivot_df = df.pivot_table(
            index=y_axis,
            columns=x_axis,
            values=value_field,
            aggfunc='mean'  # Use mean if there are duplicate entries
        )

        # Map color scheme
        colorscale_map = {
            "Blues": "Blues",
            "Reds": "Reds",
            "Greens": "Greens",
            "Viridis": "Viridis",
            "RdBu": "RdBu",
            "RdYlGn": "RdYlGn"
        }

        plotly_colorscale = colorscale_map.get(color_scheme, "Blues")

        # Reverse colorscale for diverging
        if color_scale == "diverging":
            plotly_colorscale = plotly_colorscale + "_r" if not plotly_colorscale.endswith("_r") else plotly_colorscale

        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=pivot_df.values,
            x=pivot_df.columns.tolist(),
            y=pivot_df.index.tolist(),
            colorscale=plotly_colorscale,
            text=pivot_df.values if show_values else None,
            texttemplate='%{text:.2f}' if show_values else None,
            textfont={"size": 10},
            hovertemplate='<b>%{x}</b><br><b>%{y}</b><br>Value: %{z:.2f}<extra></extra>'
        ))

        # Update layout
        fig.update_layout(
            title=title,
            xaxis_title=x_axis,
            yaxis_title=y_axis,
            template=theme,
            width=width,
            height=height,
            xaxis={'side': 'bottom'},
            yaxis={'autorange': 'reversed'}  # Top-to-bottom for better readability
        )

        # Show preview
        fig.show()

        # Determine output path
        if not output_path:
            output_dir = context.session_dir
            filename = f"heatmap.{output_format}"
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

        # Calculate metadata
        num_x_categories = len(pivot_df.columns)
        num_y_categories = len(pivot_df.index)
        data_points = num_x_categories * num_y_categories
        min_value = float(pivot_df.min().min())
        max_value = float(pivot_df.max().max())

        metadata = {
            "chartType": "heatmap",
            "xCategories": num_x_categories,
            "yCategories": num_y_categories,
            "dataPoints": data_points,
            "valueRange": {
                "min": min_value,
                "max": max_value
            },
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
        raise RuntimeError(f"Failed to create heatmap: {str(e)}")
