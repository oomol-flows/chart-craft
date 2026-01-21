#region generated meta
import typing
Inputs = typing.Dict[str, typing.Any]
class Outputs(typing.TypedDict):
    market_data: typing.NotRequired[list[dict]]
#endregion

from oocana import Context


async def main(params: Inputs, context: Context) -> Outputs:
    """Generate sample market share data"""

    market_data = [
        {"product": "Product A", "share": 35},
        {"product": "Product B", "share": 28},
        {"product": "Product C", "share": 18},
        {"product": "Product D", "share": 12},
        {"product": "Product E", "share": 4},
        {"product": "Product F", "share": 3}
    ]

    return {"market_data": market_data}
