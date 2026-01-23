#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    value: str
    title: str | None
    bins: float | None
    cumulative: bool | None
    normalized: bool | None
    showKDE: bool | None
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
from plotly.figure_factory import create_distplot
import numpy as np
import os

async def main(params: Inputs, context: Context) -> Outputs:
    try:
        # Extract parameters
        data = params["data"]
        value_field = params["value"]

        title = params.get("title") or "Histogram"
        bins = params.get("bins") or 0
        cumulative = params.get("cumulative", False)
        normalized = params.get("normalized", False)
        show_kde = params.get("showKDE", False)
        output_format = params.get("outputFormat") or "html"
        output_path = params.get("outputPath")
        theme = params.get("theme") or "plotly_white"
        width = params.get("width") or 800
        height = params.get("height") or 600

        if not data:
            raise ValueError("Data cannot be empty")

        # Convert to DataFrame
        df = pd.DataFrame(data)

        # Verify value field exists
        if value_field not in df.columns:
            raise ValueError(f"Value field '{value_field}' not found in data")

        # Extract values and remove NaN
        values = df[value_field].dropna()

        if len(values) == 0:
            raise ValueError(f"No valid numeric values found in '{value_field}'")

        # Determine number of bins
        nbins = int(bins) if bins > 0 else None

        # Create histogram with KDE if requested
        if show_kde:
            # Use distplot for histogram with KDE
            fig = create_distplot(
                [values.tolist()],
                [value_field],
                bin_size=None if nbins is None else (values.max() - values.min()) / nbins,
                show_hist=True,
                show_curve=True,
                show_rug=False
            )
            fig.update_layout(
                title=title,
                xaxis_title=value_field,
                yaxis_title="Density" if normalized else "Frequency",
                template=theme
            )
        else:
            # Create standard histogram
            histnorm = "probability density" if normalized else None

            fig = px.histogram(
                df,
                x=value_field,
                nbins=nbins,
                title=title,
                template=theme,
                histnorm=histnorm,
                cumulative=cumulative
            )

            fig.update_layout(
                xaxis_title=value_field,
                yaxis_title="Density" if normalized else "Frequency",
                bargap=0.1
            )

        # Update layout
        fig.update_layout(
            width=width,
            height=height
        )

        # Show preview
        fig.show()

        # Determine output path
        if not output_path:
            output_dir = context.session_dir
            filename = f"histogram.{output_format}"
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

        # Calculate statistics
        stats = values.describe()

        metadata = {
            "chartType": "histogram",
            "dataPoints": len(values),
            "bins": nbins or "auto",
            "cumulative": cumulative,
            "normalized": normalized,
            "statistics": {
                "count": int(stats["count"]),
                "mean": float(stats["mean"]),
                "std": float(stats["std"]),
                "min": float(stats["min"]),
                "q1": float(stats["25%"]),
                "median": float(stats["50%"]),
                "q3": float(stats["75%"]),
                "max": float(stats["max"])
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
        raise RuntimeError(f"Failed to create histogram: {str(e)}")
