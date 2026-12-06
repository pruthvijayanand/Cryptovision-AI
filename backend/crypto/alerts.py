def check_alert_condition(
    condition,
    current_price,
    target_price
):
    """
    Check whether a price alert condition is satisfied.
    """

    current_price = float(current_price)
    target_price = float(target_price)

    if condition == "PRICE_ABOVE":
        triggered = current_price >= target_price

    elif condition == "PRICE_BELOW":
        triggered = current_price <= target_price

    else:
        return {
            "status": "error",
            "message": "Unsupported alert condition."
        }

    return {
        "status": "success",
        "condition": condition,
        "current_price": current_price,
        "target_price": target_price,
        "triggered": triggered
    }