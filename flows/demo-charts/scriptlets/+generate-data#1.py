#region generated meta
import typing

class Inputs(typing.TypedDict):
    pass

class Outputs(typing.TypedDict):
    sales_data: list[dict]
#endregion

from oocana import Context


async def main(params: Inputs, context: Context) -> Outputs:
    """Generate sample sales data"""

    sales_data = [
        {"region": "North", "sales": 125000},
        {"region": "South", "sales": 98000},
        {"region": "East", "sales": 142000},
        {"region": "West", "sales": 115000},
        {"region": "Central", "sales": 88000}
    ]

    return {"sales_data": sales_data}
