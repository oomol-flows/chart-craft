#region generated meta
import typing
Inputs = typing.Dict[str, typing.Any]
class Outputs(typing.TypedDict):
    time_series_data: typing.NotRequired[list[dict]]
#endregion

from oocana import Context


async def main(params: Inputs, context: Context) -> Outputs:
    """Generate sample time series data"""

    time_series_data = [
        {"month": "2024-01", "revenue": 125000},
        {"month": "2024-02", "revenue": 135000},
        {"month": "2024-03", "revenue": 142000},
        {"month": "2024-04", "revenue": 138000},
        {"month": "2024-05", "revenue": 155000},
        {"month": "2024-06", "revenue": 168000},
        {"month": "2024-07", "revenue": 172000},
        {"month": "2024-08", "revenue": 165000},
        {"month": "2024-09", "revenue": 178000},
        {"month": "2024-10", "revenue": 185000},
        {"month": "2024-11", "revenue": 192000},
        {"month": "2024-12", "revenue": 205000}
    ]

    return {"time_series_data": time_series_data}
