#region generated meta
import typing
class Inputs(typing.TypedDict):
    data: list[dict]
    category: str | None
    value: str
    title: str | None
    orientation: typing.Literal["vertical", "horizontal"] | None
    showOutliers: bool | None
    showMean: bool | None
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
        value_field = params["value"]

        category_field = params.get("category")
        title = params.get("title") or "Box Plot"
        orientation = params.get("orientation") or "vertical"
        show_outliers = params.get("showOutliers", True)
        show_mean = params.get("showMean", False)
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

        # Check if category field exists (if provided)
        if category_field and category_field not in df.columns:
            raise ValueError(f"Category field '{category_field}' not found in data")

        # Create box plot
        if category_field:
            # Grouped box plot
            if orientation == "horizontal":
                fig = px.box(
                    df,
                    y=category_field,
                    x=value_field,
                    title=title,
                    orientation='h',
                    template=theme,
                    points='outliers' if show_outliers else False
                )
            else:
                fig = px.box(
                    df,
                    x=category_field,
                    y=value_field,
                    title=title,
                    template=theme,
                    points='outliers' if show_outliers else False
                )
        else:
            # Single box plot
            if orientation == "horizontal":
                fig = go.Figure(data=go.Box(
                    x=df[value_field],
                    name=value_field,
                    orientation='h',
                    boxpoints='outliers' if show_outliers else False,
                    boxmean=True if show_mean else False
                ))
            else:
                fig = go.Figure(data=go.Box(
                    y=df[value_field],
                    name=value_field,
                    boxpoints='outliers' if show_outliers else False,
                    boxmean=True if show_mean else False
                ))

            fig.update_layout(
                title=title,
                template=theme
            )

        # Add mean markers if requested
        if show_mean and category_field:
            fig.update_traces(boxmean=True)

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
            filename = f"box_plot.{output_format}"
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
        stats = df[value_field].describe()

        metadata = {
            "chartType": "box",
            "orientation": orientation,
            "dataPoints": len(df),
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

        if category_field:
            metadata["categories"] = len(df[category_field].unique())

        return {
            "filePath": output_path,
            "success": True,
            "metadata": metadata
        }

    except Exception as e:
        raise RuntimeError(f"Failed to create box plot: {str(e)}")
