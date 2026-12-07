from pydantic import BaseModel, ConfigDict


class OrderSummaryArgs(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    order_id: str


_SAMPLE_ORDER_STATUSES = {
    "NC-1042": "dispatched",
    "NC-1043": "processing",
}


def get_order_summary(args: OrderSummaryArgs) -> dict[str, str]:
    status = _SAMPLE_ORDER_STATUSES.get(args.order_id)
    if status is None:
        return {"error": "order_not_found"}

    return {"order_id": args.order_id, "status": status}