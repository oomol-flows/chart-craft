#region generated meta
import typing

class Inputs(typing.TypedDict):
    pass

class Outputs(typing.TypedDict):
    data: list[dict]
#endregion

from oocana import Context


async def main(params: Inputs, context: Context) -> Outputs:
    """Generate simple test data"""

    data = [
        {"product": "Laptop", "sales": 45000},
        {"product": "Phone", "sales": 78000},
        {"product": "Tablet", "sales": 32000},
        {"product": "Monitor", "sales": 25000},
        {"product": "Keyboard", "sales": 15000}
    ]

    return {"data": data}
