from decimal import Decimal

from crypto.live_price_service import get_live_crypto_prices

from .models import Portfolio, PortfolioPerformance

import numpy as np


def calculate_portfolio_performance(portfolio):
    """
    Calculate the current performance of a portfolio
    using live cryptocurrency prices.
    """

    holdings = portfolio.holdings.all()

    if not holdings.exists():
        return {
            "status": "error",
            "message": "Portfolio has no holdings."
        }

    coin_ids = list(
        holdings.values_list("coin_id", flat=True).distinct()
    )

    live_price_result = get_live_crypto_prices(coin_ids)

    if live_price_result.get("status") != "success":
        return {
            "status": "error",
            "message": "Unable to fetch live cryptocurrency prices.",
            "details": live_price_result.get("details")
        }

    live_prices = live_price_result.get("data", {})

    total_invested = Decimal("0")
    total_value = Decimal("0")

    holding_breakdown = []

    for holding in holdings:

        invested_value = (
            holding.quantity * holding.buy_price
        )

        market_data = live_prices.get(holding.coin_id)

        if not market_data:
            continue

        current_price = market_data.get("current_price")

        if current_price is None:
            continue

        current_price = Decimal(str(current_price))

        current_value = (
            holding.quantity * current_price
        )

        profit_loss = (
            current_value - invested_value
        )

        total_invested += invested_value
        total_value += current_value

        holding_breakdown.append({
            "coin_id": holding.coin_id,
            "coin_name": holding.coin_name,
            "symbol": holding.symbol,
            "quantity": float(holding.quantity),
            "buy_price": float(holding.buy_price),
            "current_price": float(current_price),
            "invested_value": float(invested_value),
            "current_value": float(current_value),
            "profit_loss": float(profit_loss),
        })

    # Calculate total portfolio profit/loss
    profit_loss = (
        total_value - total_invested
    )

    # Calculate total portfolio profit/loss percentage
    if total_invested == 0:
        profit_loss_percentage = Decimal("0")
    else:
        profit_loss_percentage = (
            profit_loss / total_invested
        ) * Decimal("100")

    # Calculate allocation percentage
    # for each cryptocurrency in the portfolio.
    for holding in holding_breakdown:

        if total_value > 0:
            allocation_percentage = (
                Decimal(str(holding["current_value"]))
                / total_value
            ) * Decimal("100")

            holding["allocation_percentage"] = float(
                round(allocation_percentage, 2)
            )

        else:
            holding["allocation_percentage"] = 0.0

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "total_invested": float(total_invested),
        "total_value": float(total_value),
        "profit_loss": float(profit_loss),
        "profit_loss_percentage": float(
            round(profit_loss_percentage, 2)
        ),
        "holding_breakdown": holding_breakdown,
    }


def calculate_portfolio_risk(portfolio):
    """
    Calculate portfolio-level risk metrics using
    the portfolio's current asset allocation.
    """

    performance = calculate_portfolio_performance(
        portfolio
    )

    if performance.get("status") != "success":
        return performance

    holdings = performance.get(
        "holding_breakdown",
        []
    )

    if not holdings:
        return {
            "status": "error",
            "message": "Portfolio has no holdings."
        }

    # Number of different assets
    asset_count = len(holdings)

    # Find the largest allocation
    largest_holding = max(
        holdings,
        key=lambda holding: holding.get(
            "allocation_percentage",
            0
        )
    )

    largest_allocation = largest_holding.get(
        "allocation_percentage",
        0
    )

    # Simple diversification score.
    #
    # More assets + lower concentration
    # produce a higher score.
    if asset_count == 1:
        diversification_score = 0
    else:
        concentration_penalty = largest_allocation

        diversification_score = (
            100
            - concentration_penalty
        )

        diversification_score = max(
            0,
            min(
                100,
                round(diversification_score, 2)
            )
        )

    if largest_allocation >= 75:
        concentration_level = "High"
    elif largest_allocation >= 50:
        concentration_level = "Moderate"
    else:
        concentration_level = "Low"

    reasons = []

    if concentration_level == "High":
        reasons.append(
            (
                f"{largest_holding['symbol']} represents "
                f"{largest_allocation:.2f}% of the portfolio."
            )
        )

    elif concentration_level == "Moderate":
        reasons.append(
            (
                f"{largest_holding['symbol']} represents "
                f"{largest_allocation:.2f}% of the portfolio."
            )
        )

    else:
        reasons.append(
            "Portfolio allocation is relatively distributed."
        )

    if asset_count < 3:
        reasons.append(
            "Portfolio contains fewer than three crypto assets."
        )

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "asset_count": asset_count,
            "largest_asset": {
                "coin_id": largest_holding["coin_id"],
                "symbol": largest_holding["symbol"],
                "allocation_percentage": largest_allocation,
            },
            "largest_allocation_percentage": largest_allocation,
            "concentration_level": concentration_level,
            "diversification_score": diversification_score,
            "reasons": reasons,
        }
    }


def calculate_portfolio_risk_contributors(portfolio):
    """
    Calculate estimated risk contribution for each
    portfolio holding.

    Risk contribution is estimated using:

        allocation percentage × historical volatility

    This is a project-specific analytical metric and
    should not be treated as investment advice.
    """

    from crypto.services import get_crypto_historical_prices

    holdings = portfolio.holdings.all()

    if not holdings.exists():
        return {
            "status": "error",
            "message": "Portfolio has no holdings."
        }

    # -------------------------------------------------
    # Get current portfolio allocation
    # -------------------------------------------------

    performance = calculate_portfolio_performance(
        portfolio
    )

    if performance.get("status") != "success":
        return performance

    holding_breakdown = performance.get(
        "holding_breakdown",
        []
    )

    allocation_map = {
        item["coin_id"]: item.get(
            "allocation_percentage",
            0
        )
        for item in holding_breakdown
    }

    contributors = []

    # -------------------------------------------------
    # Calculate volatility for each asset
    # -------------------------------------------------

    for holding in holdings:

        try:
            historical_result = (
                get_crypto_historical_prices(
                    holding.coin_id,
                    days="30"
                )
            )

            if historical_result.get("status") != "success":
                contributors.append({
                    "coin_id": holding.coin_id,
                    "coin_name": holding.coin_name,
                    "symbol": holding.symbol,
                    "allocation_percentage": round(
                        float(
                            allocation_map.get(
                                holding.coin_id,
                                0
                            )
                        ),
                        2
                    ),
                    "historical_volatility": None,
                    "risk_contribution": None,
                    "risk_contribution_percentage": None,
                    "risk_level": "Unknown",
                    "status": "insufficient_data",
                })

                continue

            prices = historical_result.get(
                "prices",
                []
            )

            if len(prices) < 10:
                contributors.append({
                    "coin_id": holding.coin_id,
                    "coin_name": holding.coin_name,
                    "symbol": holding.symbol,
                    "allocation_percentage": round(
                        float(
                            allocation_map.get(
                                holding.coin_id,
                                0
                            )
                        ),
                        2
                    ),
                    "historical_volatility": None,
                    "risk_contribution": None,
                    "risk_contribution_percentage": None,
                    "risk_level": "Unknown",
                    "status": "insufficient_data",
                })

                continue

            # -----------------------------------------
            # Extract prices
            # -----------------------------------------

            price_values = []

            for item in prices:

                try:
                    price = float(
                        item["price"]
                    )

                    if price > 0:
                        price_values.append(
                            price
                        )

                except (
                    TypeError,
                    ValueError,
                    KeyError
                ):
                    continue

            if len(price_values) < 10:
                contributors.append({
                    "coin_id": holding.coin_id,
                    "coin_name": holding.coin_name,
                    "symbol": holding.symbol,
                    "allocation_percentage": round(
                        float(
                            allocation_map.get(
                                holding.coin_id,
                                0
                            )
                        ),
                        2
                    ),
                    "historical_volatility": None,
                    "risk_contribution": None,
                    "risk_contribution_percentage": None,
                    "risk_level": "Unknown",
                    "status": "insufficient_data",
                })

                continue

            # -----------------------------------------
            # Calculate daily returns
            # -----------------------------------------

            returns = []

            for index in range(
                1,
                len(price_values)
            ):

                previous_price = (
                    price_values[index - 1]
                )

                current_price = (
                    price_values[index]
                )

                if previous_price <= 0:
                    continue

                daily_return = (
                    (
                        current_price
                        - previous_price
                    )
                    / previous_price
                ) * 100

                returns.append(
                    daily_return
                )

            if len(returns) < 2:
                contributors.append({
                    "coin_id": holding.coin_id,
                    "coin_name": holding.coin_name,
                    "symbol": holding.symbol,
                    "allocation_percentage": round(
                        float(
                            allocation_map.get(
                                holding.coin_id,
                                0
                            )
                        ),
                        2
                    ),
                    "historical_volatility": None,
                    "risk_contribution": None,
                    "risk_contribution_percentage": None,
                    "risk_level": "Unknown",
                    "status": "insufficient_data",
                })

                continue

            # -----------------------------------------
            # Historical volatility
            # -----------------------------------------

            volatility = float(
                np.std(
                    returns,
                    ddof=1
                )
            )

            volatility = round(
                volatility,
                4
            )

            # -----------------------------------------
            # Allocation
            # -----------------------------------------

            allocation = float(
                allocation_map.get(
                    holding.coin_id,
                    0
                )
            )

            # -----------------------------------------
            # Weighted risk contribution
            # -----------------------------------------

            risk_contribution = (
                allocation
                * volatility
            )

            risk_contribution = round(
                risk_contribution,
                4
            )

            # -----------------------------------------
            # Risk classification
            # -----------------------------------------

            if volatility < 1:
                risk_level = "Low"

            elif volatility < 3:
                risk_level = "Moderate"

            elif volatility < 6:
                risk_level = "High"

            else:
                risk_level = "Very High"

            contributors.append({
                "coin_id": holding.coin_id,
                "coin_name": holding.coin_name,
                "symbol": holding.symbol,
                "allocation_percentage": round(
                    allocation,
                    2
                ),
                "historical_volatility": volatility,
                "risk_contribution": (
                    risk_contribution
                ),
                "risk_contribution_percentage": None,
                "risk_level": risk_level,
                "status": "success",
            })

        except Exception as exc:

            contributors.append({
                "coin_id": holding.coin_id,
                "coin_name": holding.coin_name,
                "symbol": holding.symbol,
                "allocation_percentage": round(
                    float(
                        allocation_map.get(
                            holding.coin_id,
                            0
                        )
                    ),
                    2
                ),
                "historical_volatility": None,
                "risk_contribution": None,
                "risk_contribution_percentage": None,
                "risk_level": "Unknown",
                "status": "error",
                "message": str(exc),
            })

    # -------------------------------------------------
    # Calculate total weighted risk
    # -------------------------------------------------

    valid_contributors = [
        contributor
        for contributor in contributors
        if contributor.get(
            "risk_contribution"
        ) is not None
    ]

    total_weighted_risk = sum(
        contributor["risk_contribution"]
        for contributor in valid_contributors
    )

    # -------------------------------------------------
    # Normalize risk contribution
    # -------------------------------------------------

    for contributor in contributors:

        contribution = contributor.get(
            "risk_contribution"
        )

        if (
            contribution is not None
            and total_weighted_risk > 0
        ):

            contributor[
                "risk_contribution_percentage"
            ] = round(
                (
                    contribution
                    / total_weighted_risk
                ) * 100,
                2
            )

        else:
            contributor[
                "risk_contribution_percentage"
            ] = None

    # -------------------------------------------------
    # Rank highest risk contributor first
    # -------------------------------------------------

    contributors.sort(
        key=lambda item: (
            item.get(
                "risk_contribution_percentage"
            ) or 0
        ),
        reverse=True
    )

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "method": (
                "Allocation-weighted historical volatility"
            ),
            "lookback_days": 30,
            "total_weighted_risk": round(
                total_weighted_risk,
                4
            ),
            "contributors": contributors,
        }
    }

def calculate_portfolio_health_score(portfolio):
    """
    Calculate an explainable portfolio health score.

    The score combines available portfolio analytics:

    - Diversification: 25%
    - Performance: 25%
    - Historical volatility: 20%
    - Maximum drawdown: 20%
    - Risk trend: 10%

    When a metric does not have enough historical data,
    its weight is excluded and the remaining weights are
    normalized.

    This is a project-specific analytical score and should
    not be treated as investment advice.
    """

    # -------------------------------------------------
    # Get portfolio performance
    # -------------------------------------------------

    performance = calculate_portfolio_performance(
        portfolio
    )

    if performance.get("status") != "success":
        return performance

    # -------------------------------------------------
    # Get portfolio risk
    # -------------------------------------------------

    risk = calculate_portfolio_risk(
        portfolio
    )

    if risk.get("status") != "success":
        return risk

    # -------------------------------------------------
    # Get historical volatility
    # -------------------------------------------------

    historical_volatility = (
        calculate_portfolio_historical_volatility(
            portfolio
        )
    )

    # -------------------------------------------------
    # Get maximum drawdown
    # -------------------------------------------------

    maximum_drawdown = (
        calculate_portfolio_max_drawdown(
            portfolio
        )
    )

    # -------------------------------------------------
    # Get risk trend
    # -------------------------------------------------

    risk_trend = (
        calculate_portfolio_risk_trend(
            portfolio
        )
    )

    # -------------------------------------------------
    # Component weights
    # -------------------------------------------------

    component_weights = {
        "diversification": 25,
        "performance": 25,
        "historical_volatility": 20,
        "maximum_drawdown": 20,
        "risk_trend": 10,
    }

    components = {}

    available_weight = 0
    weighted_score = 0

    # -------------------------------------------------
    # 1. Diversification score
    # -------------------------------------------------

    diversification_score = float(
        risk["data"].get(
            "diversification_score",
            0
        )
    )

    diversification_score = max(
        0,
        min(
            100,
            diversification_score
        )
    )

    diversification_weight = (
        component_weights[
            "diversification"
        ]
    )

    components["diversification"] = {
        "score": round(
            diversification_score,
            2
        ),
        "weight": diversification_weight,
        "status": "available",
    }

    weighted_score += (
        diversification_score
        * diversification_weight
    )

    available_weight += diversification_weight

    # -------------------------------------------------
    # 2. Performance score
    # -------------------------------------------------

    profit_loss_percentage = float(
        performance.get(
            "profit_loss_percentage",
            0
        )
    )

    performance_score = (
        50
        + (
            profit_loss_percentage
            * 2
        )
    )

    performance_score = max(
        0,
        min(
            100,
            performance_score
        )
    )

    performance_weight = (
        component_weights[
            "performance"
        ]
    )

    components["performance"] = {
        "score": round(
            performance_score,
            2
        ),
        "weight": performance_weight,
        "profit_loss_percentage": round(
            profit_loss_percentage,
            2
        ),
        "status": "available",
    }

    weighted_score += (
        performance_score
        * performance_weight
    )

    available_weight += performance_weight

    # -------------------------------------------------
    # 3. Historical volatility score
    # -------------------------------------------------

    volatility_weight = (
        component_weights[
            "historical_volatility"
        ]
    )

    if (
        historical_volatility.get(
            "status"
        ) == "success"
    ):

        volatility = float(
            historical_volatility[
                "data"
            ].get(
                "historical_volatility",
                0
            )
        )

        volatility_score = (
            100
            - (
                volatility
                * 10
            )
        )

        volatility_score = max(
            0,
            min(
                100,
                volatility_score
            )
        )

        components[
            "historical_volatility"
        ] = {
            "score": round(
                volatility_score,
                2
            ),
            "weight": volatility_weight,
            "historical_volatility": round(
                volatility,
                4
            ),
            "status": "available",
        }

        weighted_score += (
            volatility_score
            * volatility_weight
        )

        available_weight += (
            volatility_weight
        )

    else:

        components[
            "historical_volatility"
        ] = {
            "score": None,
            "weight": volatility_weight,
            "status": (
                historical_volatility.get(
                    "status",
                    "insufficient_data"
                )
            ),
            "message": (
                historical_volatility.get(
                    "message"
                )
            ),
        }

    # -------------------------------------------------
    # 4. Maximum drawdown score
    # -------------------------------------------------

    drawdown_weight = (
        component_weights[
            "maximum_drawdown"
        ]
    )

    if (
        maximum_drawdown.get(
            "status"
        ) == "success"
    ):

        drawdown = float(
            maximum_drawdown[
                "data"
            ].get(
                "maximum_drawdown_percentage",
                0
            )
        )

        drawdown_score = (
            100
            - drawdown
        )

        drawdown_score = max(
            0,
            min(
                100,
                drawdown_score
            )
        )

        components[
            "maximum_drawdown"
        ] = {
            "score": round(
                drawdown_score,
                2
            ),
            "weight": drawdown_weight,
            "maximum_drawdown_percentage": round(
                drawdown,
                4
            ),
            "status": "available",
        }

        weighted_score += (
            drawdown_score
            * drawdown_weight
        )

        available_weight += (
            drawdown_weight
        )

    else:

        components[
            "maximum_drawdown"
        ] = {
            "score": None,
            "weight": drawdown_weight,
            "status": (
                maximum_drawdown.get(
                    "status",
                    "insufficient_data"
                )
            ),
            "message": (
                maximum_drawdown.get(
                    "message"
                )
            ),
        }

    # -------------------------------------------------
    # 5. Risk trend score
    # -------------------------------------------------

    trend_weight = (
        component_weights[
            "risk_trend"
        ]
    )

    if (
        risk_trend.get(
            "status"
        ) == "success"
    ):

        trend = (
            risk_trend[
                "data"
            ].get(
                "risk_trend"
            )
        )

        trend_scores = {
            "Decreasing": 100,
            "Stable": 70,
            "Increasing": 30,
        }

        trend_score = trend_scores.get(
            trend,
            50
        )

        components["risk_trend"] = {
            "score": trend_score,
            "weight": trend_weight,
            "risk_trend": trend,
            "status": "available",
        }

        weighted_score += (
            trend_score
            * trend_weight
        )

        available_weight += trend_weight

    else:

        components["risk_trend"] = {
            "score": None,
            "weight": trend_weight,
            "status": (
                risk_trend.get(
                    "status",
                    "insufficient_data"
                )
            ),
            "message": (
                risk_trend.get(
                    "message"
                )
            ),
        }

    # -------------------------------------------------
    # Calculate normalized final score
    # -------------------------------------------------

    if available_weight <= 0:
        return {
            "status": "error",
            "message": (
                "No portfolio health metrics "
                "are currently available."
            )
        }

    health_score = (
        weighted_score
        / available_weight
    )

    health_score = round(
        health_score,
        2
    )

    # -------------------------------------------------
    # Health level
    # -------------------------------------------------

    if health_score >= 80:
        health_level = "Strong"

    elif health_score >= 60:
        health_level = "Moderate"

    elif health_score >= 40:
        health_level = "Needs Attention"

    else:
        health_level = "High Risk"

    # -------------------------------------------------
    # Generate explanations
    # -------------------------------------------------

    reasons = []

    asset_count = risk["data"].get(
        "asset_count",
        0
    )

    largest_allocation = risk["data"].get(
        "largest_allocation_percentage",
        0
    )

    if asset_count < 3:
        reasons.append(
            "Portfolio contains fewer than three crypto assets."
        )

    if largest_allocation >= 50:
        reasons.append(
            f"The largest asset represents "
            f"{largest_allocation:.2f}% "
            f"of portfolio value."
        )

    if profit_loss_percentage > 0:
        reasons.append(
            f"Current portfolio profit is "
            f"{profit_loss_percentage:.2f}%."
        )

    elif profit_loss_percentage < 0:
        reasons.append(
            f"Current portfolio loss is "
            f"{abs(profit_loss_percentage):.2f}%."
        )

    if (
        historical_volatility.get(
            "status"
        ) != "success"
    ):
        reasons.append(
            "Historical volatility requires more "
            "portfolio performance history."
        )

    if (
        maximum_drawdown.get(
            "status"
        ) != "success"
    ):
        reasons.append(
            "Maximum drawdown requires more "
            "portfolio performance history."
        )

    if (
        risk_trend.get(
            "status"
        ) != "success"
    ):
        reasons.append(
            "Risk trend requires more "
            "portfolio performance history."
        )

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "health_score": health_score,
            "health_level": health_level,
            "available_component_count": sum(
                1
                for component in components.values()
                if component.get(
                    "status"
                ) == "available"
            ),
            "total_component_count": len(
                components
            ),
            "available_weight": available_weight,
            "components": components,
            "reasons": reasons,
        }
    }


def calculate_portfolio_historical_volatility(portfolio):
    """
    Calculate historical portfolio volatility using
    percentage changes between portfolio performance snapshots.

    A minimum of 10 snapshots is required before
    calculating the metric.
    """

    snapshots = PortfolioPerformance.objects.filter(
        portfolio=portfolio
    ).order_by("recorded_at")

    snapshot_count = snapshots.count()

    minimum_required = 10

    # Not enough historical data
    if snapshot_count < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough portfolio performance history "
                "to calculate historical volatility."
            ),
            "snapshot_count": snapshot_count,
            "minimum_required": minimum_required,
        }

    values = []

    for snapshot in snapshots:
        try:
            value = float(snapshot.total_value)

            if value > 0:
                values.append(value)

        except (TypeError, ValueError):
            continue

    # Need at least 10 valid values
    if len(values) < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough valid portfolio values "
                "to calculate historical volatility."
            ),
            "snapshot_count": len(values),
            "minimum_required": minimum_required,
        }

    # Calculate percentage returns between snapshots
    returns = []

    for index in range(1, len(values)):

        previous_value = values[index - 1]
        current_value = values[index]

        if previous_value <= 0:
            continue

        percentage_return = (
            (current_value - previous_value)
            / previous_value
        ) * 100

        returns.append(percentage_return)

    if len(returns) < 2:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough portfolio returns "
                "to calculate historical volatility."
            ),
            "snapshot_count": snapshot_count,
            "minimum_required": minimum_required,
        }

    # Standard deviation of portfolio returns
    volatility = float(
        np.std(
            returns,
            ddof=1
        )
    )

    volatility = round(
        volatility,
        4
    )

    # Project-specific interpretation
    if volatility < 1:
        volatility_level = "Low"

    elif volatility < 3:
        volatility_level = "Moderate"

    elif volatility < 6:
        volatility_level = "High"

    else:
        volatility_level = "Very High"

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "snapshot_count": snapshot_count,
            "return_count": len(returns),
            "historical_volatility": volatility,
            "volatility_level": volatility_level,
        }
    }


def calculate_portfolio_max_drawdown(portfolio):
    """
    Calculate the maximum drawdown of a portfolio
    using historical portfolio performance snapshots.

    Maximum drawdown measures the largest percentage
    decline from a previous portfolio peak.
    """

    snapshots = PortfolioPerformance.objects.filter(
        portfolio=portfolio
    ).order_by("recorded_at")

    snapshot_count = snapshots.count()

    minimum_required = 10

    # Not enough historical data
    if snapshot_count < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough portfolio performance history "
                "to calculate maximum drawdown."
            ),
            "snapshot_count": snapshot_count,
            "minimum_required": minimum_required,
        }

    values = []

    for snapshot in snapshots:
        try:
            value = float(snapshot.total_value)

            if value > 0:
                values.append(value)

        except (TypeError, ValueError):
            continue

    # Validate historical values
    if len(values) < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough valid portfolio values "
                "to calculate maximum drawdown."
            ),
            "snapshot_count": len(values),
            "minimum_required": minimum_required,
        }

    # Calculate maximum drawdown
    peak_value = values[0]

    maximum_drawdown_percentage = 0.0

    peak_value_at_drawdown = values[0]
    lowest_value_at_drawdown = values[0]

    for current_value in values:

        # Update portfolio peak
        if current_value > peak_value:
            peak_value = current_value

        # Calculate decline from current peak
        drawdown_percentage = (
            (peak_value - current_value)
            / peak_value
        ) * 100

        # Track largest drawdown
        if drawdown_percentage > maximum_drawdown_percentage:
            maximum_drawdown_percentage = (
                drawdown_percentage
            )

            peak_value_at_drawdown = peak_value
            lowest_value_at_drawdown = current_value

    maximum_drawdown_percentage = round(
        maximum_drawdown_percentage,
        4
    )

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "snapshot_count": snapshot_count,
            "maximum_drawdown_percentage": (
                maximum_drawdown_percentage
            ),
            "peak_value": round(
                peak_value_at_drawdown,
                2
            ),
            "lowest_value": round(
                lowest_value_at_drawdown,
                2
            ),
        }
    }


def calculate_portfolio_risk_trend(portfolio):
    """
    Analyze the trend of portfolio drawdown over time.

    A minimum of 10 snapshots is required.

    The function compares average drawdown in the
    first half of the history with average drawdown
    in the second half.

    This is a project-specific trend indicator and
    should not be treated as an investment recommendation.
    """

    snapshots = PortfolioPerformance.objects.filter(
        portfolio=portfolio
    ).order_by("recorded_at")

    snapshot_count = snapshots.count()

    minimum_required = 10

    # Not enough historical data
    if snapshot_count < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough portfolio performance history "
                "to calculate risk trend."
            ),
            "snapshot_count": snapshot_count,
            "minimum_required": minimum_required,
        }

    values = []

    for snapshot in snapshots:
        try:
            value = float(snapshot.total_value)

            if value > 0:
                values.append(value)

        except (TypeError, ValueError):
            continue

    # Validate historical values
    if len(values) < minimum_required:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough valid portfolio values "
                "to calculate risk trend."
            ),
            "snapshot_count": len(values),
            "minimum_required": minimum_required,
        }

    # Calculate drawdown at every snapshot
    drawdowns = []

    peak_value = values[0]

    for current_value in values:

        if current_value > peak_value:
            peak_value = current_value

        if peak_value <= 0:
            drawdown = 0.0
        else:
            drawdown = (
                (peak_value - current_value)
                / peak_value
            ) * 100

        drawdowns.append(drawdown)

    # Split history into two periods
    midpoint = len(drawdowns) // 2

    first_half = drawdowns[:midpoint]
    second_half = drawdowns[midpoint:]

    if not first_half or not second_half:
        return {
            "status": "insufficient_data",
            "message": (
                "Not enough historical periods "
                "to calculate risk trend."
            ),
            "snapshot_count": snapshot_count,
            "minimum_required": minimum_required,
        }

    # Average drawdown for each period
    first_half_average = float(
        np.mean(first_half)
    )

    second_half_average = float(
        np.mean(second_half)
    )

    # Difference between the two periods
    trend_change = (
        second_half_average
        - first_half_average
    )

    trend_change = round(
        trend_change,
        4
    )

    # Project-specific threshold
    trend_threshold = 0.10

    if trend_change > trend_threshold:
        risk_trend = "Increasing"

    elif trend_change < -trend_threshold:
        risk_trend = "Decreasing"

    else:
        risk_trend = "Stable"

    # Current drawdown
    current_drawdown = drawdowns[-1]

    current_drawdown = round(
        current_drawdown,
        4
    )

    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "snapshot_count": snapshot_count,
            "risk_trend": risk_trend,
            "current_drawdown_percentage": (
                current_drawdown
            ),
            "first_half_average_drawdown": round(
                first_half_average,
                4
            ),
            "second_half_average_drawdown": round(
                second_half_average,
                4
            ),
            "trend_change": trend_change,
            "trend_threshold": trend_threshold,
        }
    }


def create_portfolio_performance_snapshot(portfolio):
    """
    Calculate current portfolio performance
    and save it as a historical snapshot.
    """

    result = calculate_portfolio_performance(
        portfolio
    )

    if result.get("status") != "success":
        return result

    performance = PortfolioPerformance.objects.create(
        portfolio=portfolio,
        total_value=result["total_value"],
        total_invested=result["total_invested"],
        profit_loss=result["profit_loss"],
        profit_loss_percentage=result[
            "profit_loss_percentage"
        ],
    )

    result["snapshot_id"] = performance.id

    result["recorded_at"] = (
        performance.recorded_at.isoformat()
    )

    return result