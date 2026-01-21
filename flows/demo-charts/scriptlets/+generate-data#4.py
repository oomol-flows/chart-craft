#region generated meta
import typing
Inputs = typing.Dict[str, typing.Any]
class Outputs(typing.TypedDict):
    correlation_data: typing.NotRequired[list[dict]]
#endregion

from oocana import Context
import random


async def main(params: Inputs, context: Context) -> Outputs:
    """Generate sample correlation data (age vs income)"""

    random.seed(42)
    correlation_data = []

    # Generate correlated data: income tends to increase with age
    for i in range(50):
        age = random.randint(22, 65)
        # Income correlates with age with some noise
        base_income = 30000 + (age - 22) * 1500
        noise = random.randint(-10000, 10000)
        income = base_income + noise

        correlation_data.append({
            "age": age,
            "income": income
        })

    return {"correlation_data": correlation_data}
