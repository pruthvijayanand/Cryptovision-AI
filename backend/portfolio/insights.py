from django.utils import timezone

def generate_portfolio_insights(portfolio):
    """
    Generate structured AI-style portfolio insights.

    This is a rule-based explainable insight engine.
    It uses existing portfolio analytics and does not
    make investment recommendations.
    """

    from .services import (
        calculate_portfolio_performance,
        calculate_portfolio_risk,
        calculate_portfolio_risk_contributors,
        calculate_portfolio_health_score,
        calculate_portfolio_historical_volatility,
        calculate_portfolio_max_drawdown,
        calculate_portfolio_risk_trend,
    )

    insights = []

    # --------------------------------------------------
    # 1. Portfolio Performance
    # --------------------------------------------------

    performance = calculate_portfolio_performance(
        portfolio
    )

    if performance.get("status") != "success":
        return {
            "status": "error",
            "message": performance.get(
                "message",
                "Unable to calculate portfolio performance."
            ),
        }

    profit_loss_percentage = float(
        performance.get(
            "profit_loss_percentage",
            0
        )
    )

    if profit_loss_percentage > 0:

        insights.append({
            "type": "PERFORMANCE",
            "severity": "INFO",
            "title": "Portfolio is currently profitable",
            "message": (
                f"Current portfolio profit is "
                f"{profit_loss_percentage:.2f}%."
            ),
        })

    elif profit_loss_percentage < 0:

        severity = (
            "HIGH"
            if profit_loss_percentage <= -10
            else "MEDIUM"
        )

        insights.append({
            "type": "PERFORMANCE",
            "severity": severity,
            "title": "Portfolio is currently below invested value",
            "message": (
                f"Current portfolio loss is "
                f"{abs(profit_loss_percentage):.2f}%."
            ),
        })

    else:

        insights.append({
            "type": "PERFORMANCE",
            "severity": "INFO",
            "title": "Portfolio is near break-even",
            "message": (
                "The current portfolio value is close "
                "to the total invested amount."
            ),
        })

    # --------------------------------------------------
    # 2. Portfolio Risk / Concentration
    # --------------------------------------------------

    risk = calculate_portfolio_risk(
        portfolio
    )

    if risk.get("status") == "success":

        risk_data = risk.get(
            "data",
            {}
        )

        asset_count = risk_data.get(
            "asset_count",
            0
        )

        largest_allocation = float(
            risk_data.get(
                "largest_allocation_percentage",
                0
            )
        )

        largest_holding = risk_data.get(
            "largest_holding",
            {}
        )

        largest_symbol = (
            largest_holding.get("symbol")
            or largest_holding.get("coin_name")
            or "The largest asset"
        )

        # Concentration

        if largest_allocation >= 75:

            insights.append({
                "type": "CONCENTRATION",
                "severity": "HIGH",
                "title": "Portfolio concentration detected",
                "message": (
                    f"{largest_symbol} represents "
                    f"{largest_allocation:.2f}% "
                    f"of the portfolio."
                ),
            })

        elif largest_allocation >= 50:

            insights.append({
                "type": "CONCENTRATION",
                "severity": "MEDIUM",
                "title": "Portfolio concentration is significant",
                "message": (
                    f"{largest_symbol} represents "
                    f"{largest_allocation:.2f}% "
                    f"of the portfolio."
                ),
            })

        # Diversification

        if asset_count == 1:

            insights.append({
                "type": "DIVERSIFICATION",
                "severity": "HIGH",
                "title": "Portfolio has a single asset",
                "message": (
                    "The portfolio currently contains "
                    "only one cryptocurrency asset."
                ),
            })

        elif asset_count == 2:

            insights.append({
                "type": "DIVERSIFICATION",
                "severity": "MEDIUM",
                "title": "Portfolio diversification is limited",
                "message": (
                    "The portfolio currently contains "
                    "two cryptocurrency assets."
                ),
            })

    # --------------------------------------------------
    # 3. Risk Contributors
    # --------------------------------------------------

    risk_contributors = (
        calculate_portfolio_risk_contributors(
            portfolio
        )
    )

    if risk_contributors.get("status") == "success":

        contributor_data = risk_contributors.get(
            "data",
            {}
        )

        contributors = contributor_data.get(
            "contributors",
            []
        )

        for contributor in contributors:

            contribution_percentage = (
                contributor.get(
                    "risk_contribution_percentage"
                )
            )

            if contribution_percentage is None:
                continue

            contribution_percentage = float(
                contribution_percentage
            )

            if contribution_percentage >= 70:

                symbol = (
                    contributor.get("symbol")
                    or contributor.get("coin_name")
                    or "An asset"
                )

                insights.append({
                    "type": "RISK_CONTRIBUTION",
                    "severity": "HIGH",
                    "title": "Major risk contributor detected",
                    "message": (
                        f"{symbol} contributes approximately "
                        f"{contribution_percentage:.2f}% "
                        f"of the portfolio's estimated "
                        f"weighted risk."
                    ),
                })

    # --------------------------------------------------
    # 4. Historical Volatility
    # --------------------------------------------------

    volatility = (
        calculate_portfolio_historical_volatility(
            portfolio
        )
    )

    if volatility.get("status") == "success":

        volatility_data = volatility.get(
            "data",
            {}
        )

        volatility_value = float(
            volatility_data.get(
                "historical_volatility",
                0
            )
        )

        volatility_level = volatility_data.get(
            "volatility_level",
            "Unknown"
        )

        if volatility_value >= 6:

            insights.append({
                "type": "VOLATILITY",
                "severity": "HIGH",
                "title": "Very high portfolio volatility",
                "message": (
                    f"Historical portfolio volatility "
                    f"is {volatility_value:.2f}%."
                ),
            })

        elif volatility_value >= 3:

            insights.append({
                "type": "VOLATILITY",
                "severity": "MEDIUM",
                "title": "Elevated portfolio volatility",
                "message": (
                    f"Historical portfolio volatility "
                    f"is {volatility_value:.2f}% "
                    f"({volatility_level})."
                ),
            })

    else:

        snapshot_count = volatility.get(
            "snapshot_count",
            0
        )

        minimum_required = volatility.get(
            "minimum_required",
            10
        )

        insights.append({
            "type": "DATA",
            "severity": "INFO",
            "title": "Risk history is still developing",
            "message": (
                f"{snapshot_count} performance snapshots "
                f"are available; {minimum_required} "
                f"are required for historical volatility."
            ),
        })

    # --------------------------------------------------
    # 5. Maximum Drawdown
    # --------------------------------------------------

    drawdown = (
        calculate_portfolio_max_drawdown(
            portfolio
        )
    )

    if drawdown.get("status") == "success":

        drawdown_data = drawdown.get(
            "data",
            {}
        )

        drawdown_percentage = float(
            drawdown_data.get(
                "maximum_drawdown_percentage",
                0
            )
        )

        if drawdown_percentage >= 20:

            insights.append({
                "type": "DRAWDOWN",
                "severity": "HIGH",
                "title": "Significant historical drawdown detected",
                "message": (
                    f"Maximum historical drawdown "
                    f"is {drawdown_percentage:.2f}%."
                ),
            })

        elif drawdown_percentage >= 10:

            insights.append({
                "type": "DRAWDOWN",
                "severity": "MEDIUM",
                "title": "Historical drawdown detected",
                "message": (
                    f"Maximum historical drawdown "
                    f"is {drawdown_percentage:.2f}%."
                ),
            })

    # --------------------------------------------------
    # 6. Risk Trend
    # --------------------------------------------------

    risk_trend = (
        calculate_portfolio_risk_trend(
            portfolio
        )
    )

    if risk_trend.get("status") == "success":

        trend_data = risk_trend.get(
            "data",
            {}
        )

        trend = trend_data.get(
            "risk_trend"
        )

        if trend == "Increasing":

            insights.append({
                "type": "RISK_TREND",
                "severity": "HIGH",
                "title": "Portfolio risk trend is increasing",
                "message": (
                    "Average drawdown has increased "
                    "in the more recent part of the "
                    "available portfolio history."
                ),
            })

        elif trend == "Stable":

            insights.append({
                "type": "RISK_TREND",
                "severity": "INFO",
                "title": "Portfolio risk trend is stable",
                "message": (
                    "Recent average drawdown is broadly "
                    "similar to the earlier portfolio history."
                ),
            })

        elif trend == "Decreasing":

            insights.append({
                "type": "RISK_TREND",
                "severity": "INFO",
                "title": "Portfolio risk trend is decreasing",
                "message": (
                    "Recent average drawdown is lower "
                    "than the earlier portfolio history."
                ),
            })

    # --------------------------------------------------
    # 7. Portfolio Health
    # --------------------------------------------------

    health = (
        calculate_portfolio_health_score(
            portfolio
        )
    )

    if health.get("status") == "success":

        health_data = health.get(
            "data",
            {}
        )

        health_score = float(
            health_data.get(
                "health_score",
                0
            )
        )

        health_level = health_data.get(
            "health_level",
            "Unknown"
        )

        if health_score < 40:

            insights.append({
                "type": "HEALTH",
                "severity": "HIGH",
                "title": "Portfolio health requires attention",
                "message": (
                    f"Portfolio health score is "
                    f"{health_score:.2f}/100 "
                    f"({health_level})."
                ),
            })

        elif health_score < 60:

            insights.append({
                "type": "HEALTH",
                "severity": "MEDIUM",
                "title": "Portfolio health needs attention",
                "message": (
                    f"Portfolio health score is "
                    f"{health_score:.2f}/100 "
                    f"({health_level})."
                ),
            })

        else:

            insights.append({
                "type": "HEALTH",
                "severity": "INFO",
                "title": "Portfolio health score available",
                "message": (
                    f"Portfolio health score is "
                    f"{health_score:.2f}/100 "
                    f"({health_level})."
                ),
            })

    # --------------------------------------------------
    # 8. Return Structured Insights
    # --------------------------------------------------

       # --------------------------------------------------
    # 8. Prioritize Insights
    # --------------------------------------------------

    severity_priority = {
        "HIGH": 1,
        "MEDIUM": 2,
        "LOW": 3,
        "INFO": 4,
    }

    for insight in insights:
        insight["priority"] = severity_priority.get(
            insight.get("severity"),
            5
        )

    insights.sort(
        key=lambda item: item.get(
            "priority",
            5
        )
    )

    severity_summary = {
        "high": 0,
        "medium": 0,
        "low": 0,
        "info": 0,
    }

        # --------------------------------------------------
    # 9. Generate Insight Summary
    # --------------------------------------------------

    high_insights = [
        insight
        for insight in insights
        if insight.get("severity") == "HIGH"
    ]

    medium_insights = [
        insight
        for insight in insights
        if insight.get("severity") == "MEDIUM"
    ]

    performance_insight = next(
        (
            insight
            for insight in insights
            if insight.get("type") == "PERFORMANCE"
        ),
        None
    )

    if high_insights:
        summary = (
            f"Your portfolio currently has "
            f"{len(high_insights)} high-priority "
            f"risk insight"
        )

        if len(high_insights) != 1:
            summary += "s"

        summary += " that may require attention."

    elif medium_insights:
        summary = (
            "Your portfolio has some areas "
            "that may require attention."
        )

    elif performance_insight:
        summary = (
            "Your portfolio is currently showing "
            "positive performance with no major "
            "risk insights detected."
        )

    else:
        summary = (
            "Portfolio analysis completed successfully."
        )

    # --------------------------------------------------
    # 10. Select Key Insight
    # --------------------------------------------------

    key_insight = None

    if insights:
        key_insight = insights[0]


    for insight in insights:
        severity = (
            insight.get("severity", "")
            .lower()
        )

        if severity in severity_summary:
            severity_summary[severity] += 1

    # --------------------------------------------------
    # 11.  Return AI Insight Analysis
    # --------------------------------------------------

    
    return {
        "status": "success",
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "data": {
            "summary": summary,
            "key_insight": key_insight,
            "insight_count": len(insights),
            "severity_summary": severity_summary,
            "generated_at": timezone.now().isoformat(),
            "insights": insights,
        },
    }