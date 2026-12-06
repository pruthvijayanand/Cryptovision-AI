def analyze_portfolio_concentration(holdings):

    if not holdings:
        return {
            "concentration_score": 0,
            "risk_level": "Low",
            "largest_holding": None,
            "insights": []
        }

    total_value = sum(
        float(
            holding.get("current_value", 0)
        )
        for holding in holdings
    )

    if total_value <= 0:
        return {
            "concentration_score": 0,
            "risk_level": "Low",
            "largest_holding": None,
            "insights": []
        }

    largest_holding = max(
        holdings,
        key=lambda holding: float(
            holding.get("current_value", 0)
        )
    )

    largest_value = float(
        largest_holding.get("current_value", 0)
    )

    largest_percentage = (
        largest_value / total_value
    ) * 100

    insights = []

    if largest_percentage >= 75:
        concentration_score = 90
        risk_level = "High"

        insights.append(
            "Portfolio is highly concentrated in one asset."
        )

    elif largest_percentage >= 50:
        concentration_score = 70
        risk_level = "Moderate"

        insights.append(
            "Portfolio has significant concentration in one asset."
        )

    elif largest_percentage >= 30:
        concentration_score = 45
        risk_level = "Moderate"

        insights.append(
            "Portfolio has moderate asset concentration."
        )

    else:
        concentration_score = 20
        risk_level = "Low"

        insights.append(
            "Portfolio is relatively diversified."
        )

    if len(holdings) == 1:

        insights.append(
            "Only one cryptocurrency is currently held."
        )

    elif len(holdings) >= 5:

        insights.append(
            "Portfolio contains multiple cryptocurrency assets."
        )

    return {
        "concentration_score": concentration_score,
        "risk_level": risk_level,
        "largest_holding": {
            "coin_id": largest_holding.get("coin_id"),
            "coin_name": largest_holding.get("coin_name"),
            "symbol": largest_holding.get("symbol"),
            "allocation_percent": round(
                largest_percentage,
                2
            )
        },
        "insights": insights
    }

def analyze_portfolio_diversification(holdings):
    """
    Analyze how diversified a crypto portfolio is
    based on the number of assets and their allocation.
    """

    if not holdings:
        return {
            "diversification_score": 0,
            "diversification_level": "Low",
            "asset_count": 0,
            "largest_allocation": 0,
            "insights": []
        }

    asset_count = len(holdings)

    allocations = [
        float(
            holding.get("allocation_percent", 0)
        )
        for holding in holdings
    ]

    largest_allocation = max(allocations)

    insights = []

    # ---------------------------------------------
    # Determine diversification score
    # ---------------------------------------------

    if asset_count == 1:

        diversification_score = 10
        diversification_level = "Very Low"

        insights.append(
            "Portfolio contains only one cryptocurrency."
        )

    elif largest_allocation >= 75:

        diversification_score = 20
        diversification_level = "Low"

        insights.append(
            "Portfolio diversification is low."
        )

        insights.append(
            "One cryptocurrency represents most of the portfolio value."
        )

    elif largest_allocation >= 50:

        diversification_score = 40
        diversification_level = "Moderate"

        insights.append(
            "Portfolio has moderate diversification."
        )

        insights.append(
            "One cryptocurrency has a significant portfolio allocation."
        )

    elif largest_allocation >= 30:

        diversification_score = 65
        diversification_level = "Good"

        insights.append(
            "Portfolio has a reasonably diversified allocation."
        )

    else:

        diversification_score = 85
        diversification_level = "High"

        insights.append(
            "Portfolio is well diversified across assets."
        )

    # ---------------------------------------------
    # Additional asset-count insights
    # ---------------------------------------------

    if asset_count == 2:

        insights.append(
            "Portfolio contains only two cryptocurrency assets."
        )

    elif 3 <= asset_count < 5:

        insights.append(
            "Portfolio contains several cryptocurrency assets."
        )

    elif asset_count >= 5:

        insights.append(
            "Portfolio contains multiple cryptocurrency assets."
        )

    # ---------------------------------------------
    # Return analysis
    # ---------------------------------------------

    return {
        "diversification_score": diversification_score,
        "diversification_level": diversification_level,
        "asset_count": asset_count,
        "largest_allocation": round(
            largest_allocation,
            2
        ),
        "insights": insights
    }

def calculate_portfolio_risk(
    concentration_analysis,
    diversification_analysis,
    profit_loss_percent
):
    """
    Calculate an overall portfolio risk score.

    Higher score = higher portfolio risk.
    """

    concentration_score = float(
        concentration_analysis.get(
            "concentration_score",
            0
        )
    )

    diversification_score = float(
        diversification_analysis.get(
            "diversification_score",
            0
        )
    )

    profit_loss_percent = float(
        profit_loss_percent
    )

    # ---------------------------------------------
    # Concentration risk
    # ---------------------------------------------

    concentration_risk = concentration_score

    # ---------------------------------------------
    # Diversification risk
    # ---------------------------------------------
    #
    # High diversification score means LOWER risk.
    # Therefore convert it into a risk score.
    #

    diversification_risk = (
        100 - diversification_score
    )

    # ---------------------------------------------
    # Performance risk
    # ---------------------------------------------

    if profit_loss_percent <= -20:

        performance_risk = 80

    elif profit_loss_percent <= -10:

        performance_risk = 60

    elif profit_loss_percent < 0:

        performance_risk = 40

    elif profit_loss_percent < 10:

        performance_risk = 25

    else:

        performance_risk = 10

    # ---------------------------------------------
    # Weighted portfolio risk
    # ---------------------------------------------

    overall_risk_score = (
        (concentration_risk * 0.50) +
        (diversification_risk * 0.35) +
        (performance_risk * 0.15)
    )

    overall_risk_score = round(
        min(
            100,
            max(
                0,
                overall_risk_score
            )
        ),
        2
    )

    # ---------------------------------------------
    # Determine risk level
    # ---------------------------------------------

    if overall_risk_score >= 75:

        risk_level = "Extreme"

    elif overall_risk_score >= 50:

        risk_level = "High"

    elif overall_risk_score >= 25:

        risk_level = "Moderate"

    else:

        risk_level = "Low"

    # ---------------------------------------------
    # Generate insights
    # ---------------------------------------------

    insights = []

    if concentration_risk >= 75:

        insights.append(
            "High concentration is increasing portfolio risk."
        )

    elif concentration_risk >= 50:

        insights.append(
            "Portfolio concentration contributes to overall risk."
        )

    if diversification_risk >= 75:

        insights.append(
            "Low diversification increases portfolio risk."
        )

    elif diversification_risk >= 50:

        insights.append(
            "Portfolio diversification could be improved."
        )

    if profit_loss_percent < 0:

        insights.append(
            "Portfolio is currently below its invested value."
        )

    elif profit_loss_percent >= 10:

        insights.append(
            "Portfolio currently has positive performance."
        )

    return {
        "overall_risk_score": overall_risk_score,
        "risk_level": risk_level,
        "components": {
            "concentration_risk": concentration_risk,
            "diversification_risk": diversification_risk,
            "performance_risk": performance_risk
        },
        "insights": insights
    }

def analyze_asset_risk(
    holding,
    market_risk=None
):
    """
    Analyze the risk of an individual cryptocurrency
    using portfolio allocation, performance, and
    crypto market risk.
    """

    allocation = float(
        holding.get(
            "allocation_percent",
            0
        )
    )

    profit_loss_percent = float(
        holding.get(
            "profit_loss_percent",
            0
        )
    )

    coin_name = holding.get(
        "coin_name",
        "Unknown"
    )

    symbol = holding.get(
        "symbol",
        ""
    )

    risk_score = 0
    reasons = []

    # ---------------------------------------------
    # Allocation risk
    # ---------------------------------------------

    if allocation >= 75:

        risk_score += 40

        reasons.append(
            "Very high portfolio allocation."
        )

    elif allocation >= 50:

        risk_score += 30

        reasons.append(
            "High portfolio allocation."
        )

    elif allocation >= 30:

        risk_score += 20

        reasons.append(
            "Moderate portfolio allocation."
        )

    else:

        risk_score += 10

        reasons.append(
            "Relatively small portfolio allocation."
        )

    # ---------------------------------------------
    # Performance risk
    # ---------------------------------------------

    if profit_loss_percent <= -20:

        risk_score += 30

        reasons.append(
            "Large unrealized loss."
        )

    elif profit_loss_percent <= -10:

        risk_score += 20

        reasons.append(
            "Significant unrealized loss."
        )

    elif profit_loss_percent < 0:

        risk_score += 10

        reasons.append(
            "Asset is currently below its purchase value."
        )

    elif profit_loss_percent >= 20:

        risk_score += 5

        reasons.append(
            "Asset currently has strong positive performance."
        )

    else:

        risk_score += 5

        reasons.append(
            "Asset performance is relatively stable."
        )

    # ---------------------------------------------
    # Market risk
    # ---------------------------------------------

    market_risk_score = None
    market_risk_level = None
    market_volatility = None
    market_sentiment_score = None

    if market_risk:

        market_risk_score = float(
            market_risk.get(
                "risk_score",
                0
            )
        )

        market_risk_level = market_risk.get(
            "risk_level"
        )

        market_volatility = market_risk.get(
            "volatility"
        )

        market_sentiment_score = market_risk.get(
            "sentiment_score"
        )

        # Add a weighted contribution from
        # the crypto market-risk engine.
        risk_score += (
            market_risk_score * 0.25
        )

        if market_risk_score >= 75:

            reasons.append(
                "Crypto market conditions indicate very high risk."
            )

        elif market_risk_score >= 50:

            reasons.append(
                "Crypto market conditions indicate elevated risk."
            )

        elif market_risk_score >= 25:

            reasons.append(
                "Crypto market conditions indicate moderate risk."
            )

        else:

            reasons.append(
                "Crypto market conditions indicate relatively low risk."
            )

    # ---------------------------------------------
    # Normalize final score
    # ---------------------------------------------

    risk_score = round(
        min(
            100,
            max(
                0,
                risk_score
            )
        ),
        2
    )

    # ---------------------------------------------
    # Risk level
    # ---------------------------------------------

    if risk_score >= 75:

        risk_level = "Extreme"

    elif risk_score >= 50:

        risk_level = "High"

    elif risk_score >= 25:

        risk_level = "Moderate"

    else:

        risk_level = "Low"

    return {
        "coin_id": holding.get(
            "coin_id"
        ),

        "coin_name": coin_name,

        "symbol": symbol,

        "risk_score": risk_score,

        "risk_level": risk_level,

        "allocation_percent": round(
            allocation,
            2
        ),

        "profit_loss_percent": round(
            profit_loss_percent,
            2
        ),

        "market_risk": {
            "risk_score": market_risk_score,
            "risk_level": market_risk_level,
            "volatility": market_volatility,
            "sentiment_score": market_sentiment_score
        },

        "reasons": reasons
    }
def rank_asset_risk(asset_risk_analysis):
    """
    Rank portfolio assets from highest to lowest
    individual risk.
    """

    if not asset_risk_analysis:
        return {
            "highest_risk_asset": None,
            "lowest_risk_asset": None,
            "ranking": []
        }

    sorted_assets = sorted(
        asset_risk_analysis,
        key=lambda asset: float(
            asset.get("risk_score", 0)
        ),
        reverse=True
    )

    ranking = []

    for index, asset in enumerate(
        sorted_assets,
        start=1
    ):

        ranking.append(
            {
                "rank": index,
                "coin_id": asset.get(
                    "coin_id"
                ),
                "coin_name": asset.get(
                    "coin_name"
                ),
                "symbol": asset.get(
                    "symbol"
                ),
                "risk_score": asset.get(
                    "risk_score"
                ),
                "risk_level": asset.get(
                    "risk_level"
                )
            }
        )

    highest = sorted_assets[0]
    lowest = sorted_assets[-1]

    return {
        "highest_risk_asset": {
            "coin_id": highest.get(
                "coin_id"
            ),
            "coin_name": highest.get(
                "coin_name"
            ),
            "symbol": highest.get(
                "symbol"
            ),
            "risk_score": highest.get(
                "risk_score"
            ),
            "risk_level": highest.get(
                "risk_level"
            )
        },

        "lowest_risk_asset": {
            "coin_id": lowest.get(
                "coin_id"
            ),
            "coin_name": lowest.get(
                "coin_name"
            ),
            "symbol": lowest.get(
                "symbol"
            ),
            "risk_score": lowest.get(
                "risk_score"
            ),
            "risk_level": lowest.get(
                "risk_level"
            )
        },

        "ranking": ranking
    }

def calculate_risk_contributors(asset_risk_analysis):
    """
    Calculate how much each asset contributes
    to the portfolio's overall asset risk.
    """

    if not asset_risk_analysis:
        return {
            "total_risk_contribution": 0,
            "highest_contributor": None,
            "contributors": []
        }

    total_weighted_risk = 0

    for asset in asset_risk_analysis:

        risk_score = float(
            asset.get(
                "risk_score",
                0
            )
        )

        allocation = float(
            asset.get(
                "allocation_percent",
                0
            )
        )

        weighted_risk = (
            risk_score *
            allocation
        )

        total_weighted_risk += (
            weighted_risk
        )

    contributors = []

    for asset in asset_risk_analysis:

        risk_score = float(
            asset.get(
                "risk_score",
                0
            )
        )

        allocation = float(
            asset.get(
                "allocation_percent",
                0
            )
        )

        weighted_risk = (
            risk_score *
            allocation
        )

        if total_weighted_risk > 0:

            contribution_percent = (
                weighted_risk /
                total_weighted_risk
            ) * 100

        else:

            contribution_percent = 0

        contributors.append(
            {
                "coin_id": asset.get(
                    "coin_id"
                ),

                "coin_name": asset.get(
                    "coin_name"
                ),

                "symbol": asset.get(
                    "symbol"
                ),

                "risk_score": risk_score,

                "allocation_percent": round(
                    allocation,
                    2
                ),

                "risk_contribution_percent": round(
                    contribution_percent,
                    2
                )
            }
        )

    # Highest contributor first
    contributors.sort(
        key=lambda asset: asset[
            "risk_contribution_percent"
        ],
        reverse=True
    )

    highest = contributors[0]

    return {
        "total_risk_contribution": round(
            sum(
                asset[
                    "risk_contribution_percent"
                ]
                for asset in contributors
            ),
            2
        ),

        "highest_contributor": highest,

        "contributors": contributors
    }

def calculate_portfolio_health_score(
    overall_risk_analysis,
    diversification_analysis,
    profit_loss_percent
):
    """
    Calculate an overall portfolio health score
    from 0 to 100.

    Higher score = healthier portfolio.
    """

    overall_risk_score = float(
        overall_risk_analysis.get(
            "overall_risk_score",
            0
        )
    )

    diversification_score = float(
        diversification_analysis.get(
            "diversification_score",
            0
        )
    )

    profit_loss_percent = float(
        profit_loss_percent
    )

    # ---------------------------------------------
    # Risk component
    # ---------------------------------------------
    risk_health = 100 - overall_risk_score

    # ---------------------------------------------
    # Diversification component
    # ---------------------------------------------
    diversification_health = (
        diversification_score
    )

    # ---------------------------------------------
    # Performance component
    # ---------------------------------------------

    if profit_loss_percent >= 20:

        performance_health = 100

    elif profit_loss_percent >= 10:

        performance_health = 90

    elif profit_loss_percent >= 0:

        performance_health = 75

    elif profit_loss_percent >= -10:

        performance_health = 50

    elif profit_loss_percent >= -20:

        performance_health = 30

    else:

        performance_health = 10

    # ---------------------------------------------
    # Weighted health score
    # ---------------------------------------------

    health_score = (
        (risk_health * 0.45) +
        (diversification_health * 0.35) +
        (performance_health * 0.20)
    )

    health_score = round(
        min(
            100,
            max(
                0,
                health_score
            )
        ),
        2
    )

    # ---------------------------------------------
    # Health level
    # ---------------------------------------------

    if health_score >= 80:

        health_level = "Excellent"

    elif health_score >= 65:

        health_level = "Good"

    elif health_score >= 50:

        health_level = "Moderate"

    elif health_score >= 30:

        health_level = "Weak"

    else:

        health_level = "Poor"

    # ---------------------------------------------
    # Insights
    # ---------------------------------------------

    insights = []

    if overall_risk_score >= 75:

        insights.append(
            "Portfolio has very high overall risk."
        )

    elif overall_risk_score >= 50:

        insights.append(
            "Portfolio has elevated overall risk."
        )

    else:

        insights.append(
            "Portfolio risk is relatively controlled."
        )

    if diversification_score < 30:

        insights.append(
            "Portfolio diversification is very low."
        )

    elif diversification_score < 60:

        insights.append(
            "Portfolio diversification could be improved."
        )

    else:

        insights.append(
            "Portfolio has a healthy level of diversification."
        )

    if profit_loss_percent >= 10:

        insights.append(
            "Portfolio currently has positive performance."
        )

    elif profit_loss_percent >= 0:

        insights.append(
            "Portfolio is currently profitable."
        )

    else:

        insights.append(
            "Portfolio is currently below its invested value."
        )

    return {
        "health_score": health_score,

        "health_level": health_level,

        "components": {
            "risk_health": round(
                risk_health,
                2
            ),

            "diversification_health": round(
                diversification_health,
                2
            ),

            "performance_health": round(
                performance_health,
                2
            )
        },

        "insights": insights
    }

def generate_portfolio_insights(
    concentration_analysis,
    diversification_analysis,
    overall_risk_analysis,
    asset_risk_ranking,
    risk_contributors,
    portfolio_health,
    profit_loss_percent
):
    """
    Generate human-readable portfolio insights
    from portfolio analytics.
    """

    insights = []

    # ---------------------------------------------
    # Portfolio health
    # ---------------------------------------------

    health_score = float(
        portfolio_health.get(
            "health_score",
            0
        )
    )

    health_level = portfolio_health.get(
        "health_level",
        "Unknown"
    )

    insights.append(
        f"Portfolio health is {health_level} "
        f"with a score of {health_score}/100."
    )

    # ---------------------------------------------
    # Overall risk
    # ---------------------------------------------

    overall_risk_score = float(
        overall_risk_analysis.get(
            "overall_risk_score",
            0
        )
    )

    overall_risk_level = overall_risk_analysis.get(
        "risk_level",
        "Unknown"
    )

    if overall_risk_score >= 75:

        insights.append(
            "Portfolio has extreme overall risk "
            "and requires careful risk management."
        )

    elif overall_risk_score >= 50:

        insights.append(
            f"Portfolio has {overall_risk_level.lower()} "
            "overall risk."
        )

    else:

        insights.append(
            "Portfolio risk is relatively controlled."
        )

    # ---------------------------------------------
    # Concentration
    # ---------------------------------------------

    largest_holding = concentration_analysis.get(
        "largest_holding"
    )

    if largest_holding:

        allocation = float(
            largest_holding.get(
                "allocation_percent",
                0
            )
        )

        coin_name = largest_holding.get(
            "coin_name",
            "Unknown"
        )

        if allocation >= 75:

            insights.append(
                f"{coin_name} represents "
                f"{allocation:.2f}% of the portfolio, "
                "creating very high concentration risk."
            )

        elif allocation >= 50:

            insights.append(
                f"{coin_name} represents "
                f"{allocation:.2f}% of the portfolio, "
                "creating significant concentration risk."
            )

    # ---------------------------------------------
    # Diversification
    # ---------------------------------------------

    diversification_level = (
        diversification_analysis.get(
            "diversification_level",
            "Unknown"
        )
    )

    asset_count = int(
        diversification_analysis.get(
            "asset_count",
            0
        )
    )

    if asset_count <= 2:

        insights.append(
            f"Portfolio contains only {asset_count} "
            "cryptocurrency assets, limiting diversification."
        )

    elif diversification_level == "Low":

        insights.append(
            "Portfolio diversification is currently low."
        )

    # ---------------------------------------------
    # Highest risk asset
    # ---------------------------------------------

    highest_risk_asset = (
        asset_risk_ranking.get(
            "highest_risk_asset"
        )
    )

    if highest_risk_asset:

        coin_name = highest_risk_asset.get(
            "coin_name",
            "Unknown"
        )

        risk_score = float(
            highest_risk_asset.get(
                "risk_score",
                0
            )
        )

        risk_level = highest_risk_asset.get(
            "risk_level",
            "Unknown"
        )

        insights.append(
            f"{coin_name} is the highest-risk "
            f"portfolio asset with a risk score of "
            f"{risk_score:.2f} ({risk_level})."
        )

    # ---------------------------------------------
    # Highest risk contributor
    # ---------------------------------------------

    highest_contributor = (
        risk_contributors.get(
            "highest_contributor"
        )
    )

    if highest_contributor:

        coin_name = highest_contributor.get(
            "coin_name",
            "Unknown"
        )

        contribution = float(
            highest_contributor.get(
                "risk_contribution_percent",
                0
            )
        )

        if contribution >= 50:

            insights.append(
                f"{coin_name} contributes "
                f"{contribution:.2f}% of the portfolio's "
                "asset risk."
            )

    # ---------------------------------------------
    # Portfolio performance
    # ---------------------------------------------

    profit_loss_percent = float(
        profit_loss_percent
    )

    if profit_loss_percent >= 20:

        insights.append(
            f"Portfolio is performing strongly with "
            f"a gain of {profit_loss_percent:.2f}%."
        )

    elif profit_loss_percent > 0:

        insights.append(
            f"Portfolio is currently profitable with "
            f"a gain of {profit_loss_percent:.2f}%."
        )

    elif profit_loss_percent < 0:

        insights.append(
            f"Portfolio is currently below its "
            f"invested value by {abs(profit_loss_percent):.2f}%."
        )

    else:

        insights.append(
            "Portfolio is currently near its invested value."
        )

    # ---------------------------------------------
    # Recommendations
    # ---------------------------------------------

    recommendations = []

    if largest_holding:

        allocation = float(
            largest_holding.get(
                "allocation_percent",
                0
            )
        )

        if allocation >= 75:

            recommendations.append(
                "Consider reducing concentration "
                "in the largest asset."
            )

    if asset_count <= 2:

        recommendations.append(
            "Consider adding assets from different "
            "cryptocurrency categories to improve diversification."
        )

    if overall_risk_score >= 50:

        recommendations.append(
            "Review high-risk assets and consider "
            "using position sizing to manage portfolio risk."
        )

    if profit_loss_percent > 10:

        recommendations.append(
            "Consider periodically reviewing portfolio "
            "allocation after significant gains."
        )

    return {
        "summary": (
            f"Portfolio health is {health_level} "
            f"at {health_score:.2f}/100 with "
            f"{overall_risk_level.lower()} overall risk."
        ),

        "insights": insights,

        "recommendations": recommendations,

        "insight_count": len(insights),

        "recommendation_count": len(
            recommendations
        )
    }

def generate_portfolio_recommendation(
    concentration_analysis,
    diversification_analysis,
    overall_risk_analysis,
    risk_contributors,
    portfolio_health,
    profit_loss_percent
):
    """
    Generate a structured portfolio recommendation
    based on portfolio risk and performance.
    """

    recommendations = []

    # ---------------------------------------------
    # Extract values
    # ---------------------------------------------

    overall_risk_score = float(
        overall_risk_analysis.get(
            "overall_risk_score",
            0
        )
    )

    health_score = float(
        portfolio_health.get(
            "health_score",
            0
        )
    )

    diversification_score = float(
        diversification_analysis.get(
            "diversification_score",
            0
        )
    )

    asset_count = int(
        diversification_analysis.get(
            "asset_count",
            0
        )
    )

    profit_loss_percent = float(
        profit_loss_percent
    )

    highest_contributor = (
        risk_contributors.get(
            "highest_contributor"
        )
    )

    largest_holding = (
        concentration_analysis.get(
            "largest_holding"
        )
    )

    # ---------------------------------------------
    # Determine portfolio action
    # ---------------------------------------------

    if overall_risk_score >= 75:

        action = "REDUCE RISK"
        priority = "CRITICAL"

    elif overall_risk_score >= 50:

        action = "REDUCE RISK"
        priority = "HIGH"

    elif health_score >= 65:

        action = "MAINTAIN"
        priority = "LOW"

    else:

        action = "IMPROVE PORTFOLIO"
        priority = "MEDIUM"

    # ---------------------------------------------
    # Concentration recommendation
    # ---------------------------------------------

    if largest_holding:

        allocation = float(
            largest_holding.get(
                "allocation_percent",
                0
            )
        )

        coin_name = largest_holding.get(
            "coin_name",
            "Unknown"
        )

        if allocation >= 75:

            recommendations.append(
                {
                    "type": "CONCENTRATION",
                    "priority": "HIGH",
                    "asset": coin_name,
                    "message": (
                        f"{coin_name} represents "
                        f"{allocation:.2f}% of the portfolio. "
                        "Consider reducing concentration "
                        "to lower portfolio risk."
                    )
                }
            )

        elif allocation >= 50:

            recommendations.append(
                {
                    "type": "CONCENTRATION",
                    "priority": "MEDIUM",
                    "asset": coin_name,
                    "message": (
                        f"{coin_name} represents "
                        f"{allocation:.2f}% of the portfolio. "
                        "Consider reviewing its allocation."
                    )
                }
            )

    # ---------------------------------------------
    # Diversification recommendation
    # ---------------------------------------------

    if asset_count <= 2:

        recommendations.append(
            {
                "type": "DIVERSIFICATION",
                "priority": "HIGH",
                "asset": None,
                "message": (
                    "Portfolio contains only "
                    f"{asset_count} assets. "
                    "Consider diversifying across "
                    "different cryptocurrency categories."
                )
            }
        )

    elif diversification_score < 50:

        recommendations.append(
            {
                "type": "DIVERSIFICATION",
                "priority": "MEDIUM",
                "asset": None,
                "message": (
                    "Portfolio diversification is relatively low. "
                    "Consider improving asset allocation."
                )
            }
        )

    # ---------------------------------------------
    # Risk contributor recommendation
    # ---------------------------------------------

    if highest_contributor:

        contribution = float(
            highest_contributor.get(
                "risk_contribution_percent",
                0
            )
        )

        coin_name = highest_contributor.get(
            "coin_name",
            "Unknown"
        )

        if contribution >= 50:

            recommendations.append(
                {
                    "type": "RISK_CONTRIBUTION",
                    "priority": "HIGH",
                    "asset": coin_name,
                    "message": (
                        f"{coin_name} contributes "
                        f"{contribution:.2f}% of portfolio "
                        "asset risk. Review its position size."
                    )
                }
            )

    # ---------------------------------------------
    # Performance recommendation
    # ---------------------------------------------

    if profit_loss_percent >= 20:

        recommendations.append(
            {
                "type": "PERFORMANCE",
                "priority": "MEDIUM",
                "asset": None,
                "message": (
                    "Portfolio has generated significant gains. "
                    "Consider reviewing allocation and "
                    "risk exposure after strong performance."
                )
            }
        )

    elif profit_loss_percent < -20:

        recommendations.append(
            {
                "type": "PERFORMANCE",
                "priority": "HIGH",
                "asset": None,
                "message": (
                    "Portfolio has experienced a significant loss. "
                    "Review risk exposure and individual asset performance."
                )
            }
        )

    # ---------------------------------------------
    # Overall recommendation
    # ---------------------------------------------

    if not recommendations:

        recommendations.append(
            {
                "type": "GENERAL",
                "priority": "LOW",
                "asset": None,
                "message": (
                    "Portfolio currently has no major "
                    "structural risk issues."
                )
            }
        )

    # ---------------------------------------------
    # Return structured result
    # ---------------------------------------------

    return {
        "action": action,

        "priority": priority,

        "health_score": health_score,

        "overall_risk_score": overall_risk_score,

        "recommendations": recommendations,

        "recommendation_count": len(
            recommendations
        )
    }