import time

from decimal import Decimal

from rest_framework import generics, permissions, status
from rest_framework.response import Response

from .models import Portfolio, PortfolioHolding, PortfolioPerformance

from .serializers import (
    PortfolioSerializer,
    PortfolioHoldingSerializer,
    PortfolioPerformanceSerializer,
)

from .analytics import (
    analyze_portfolio_concentration,
    analyze_portfolio_diversification,
    calculate_portfolio_risk,
    analyze_asset_risk,
    rank_asset_risk,
    calculate_risk_contributors,
    calculate_portfolio_health_score,
    generate_portfolio_insights,
    generate_portfolio_recommendation,
)

from crypto.services import (
    get_crypto_market_risk
    
)

from crypto.live_price_service import get_live_crypto_prices

from concurrent.futures import ThreadPoolExecutor,as_completed

from django.shortcuts import get_object_or_404

class PortfolioListCreateView(generics.ListCreateAPIView):

    serializer_class = PortfolioSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(
            user=self.request.user
        ).prefetch_related("holdings")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PortfolioDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = PortfolioSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(
            user=self.request.user
        ).prefetch_related("holdings")


class PortfolioHoldingCreateView(generics.CreateAPIView):

    serializer_class = PortfolioHoldingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        portfolio_id = self.kwargs["portfolio_id"]

        portfolio = get_object_or_404(
            Portfolio,
            id=portfolio_id,
            user=self.request.user
        )

        serializer.save(portfolio=portfolio)


class PortfolioHoldingDeleteView(generics.DestroyAPIView):

    serializer_class = PortfolioHoldingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        portfolio_id = self.kwargs["portfolio_id"]

        return PortfolioHolding.objects.filter(
            portfolio_id=portfolio_id,
            portfolio__user=self.request.user
        )


class PortfolioSummaryView(generics.GenericAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, portfolio_id):

        request_start = time.perf_counter()

        print("\n========== PORTFOLIO SUMMARY PERFORMANCE ==========")

        # ---------------------------------------------
        # Get user's portfolio and holdings
        # ---------------------------------------------

        db_start = time.perf_counter()

        try:
            portfolio = (
                Portfolio.objects
                .prefetch_related("holdings")
                .get(
                    id=portfolio_id,
                    user=request.user
                )
            )

        except Portfolio.DoesNotExist:
            return Response(
                {"error": "Portfolio not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        # Convert prefetched holdings to a list once
        holdings = list(portfolio.holdings.all())

        if not holdings:
            return Response(
                {"error": "Portfolio has no holdings."},
                status=status.HTTP_400_BAD_REQUEST
            )

        print(
            f"[PERF] Database and holdings: "
            f"{time.perf_counter() - db_start:.2f} seconds"
        )

        # ---------------------------------------------
        # Get unique CoinGecko IDs
        # ---------------------------------------------

        coin_ids = list({
            holding.coin_id
            for holding in holdings
        })

        # ---------------------------------------------
        # Fetch live prices
        # ---------------------------------------------

        price_start = time.perf_counter()

        price_result = get_live_crypto_prices(coin_ids)

        print(
            f"[PERF] Live prices: "
            f"{time.perf_counter() - price_start:.2f} seconds"
        )

        if price_result.get("status") != "success":
            return Response(
                {
                    "error": "Unable to fetch live crypto prices.",
                    "details": price_result.get("message"),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        market_data = price_result.get("data", {})

        # Validate that every holding has a usable price
        missing_prices = [
            coin_id
            for coin_id in coin_ids
            if (
                not market_data.get(coin_id)
                or market_data[coin_id].get("current_price") is None
            )
        ]

        if missing_prices:
            return Response(
                {
                    "error": "Prices unavailable for some portfolio assets.",
                    "missing_coin_ids": missing_prices,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        # ---------------------------------------------
        # Calculate portfolio metrics
        # ---------------------------------------------

        calculation_start = time.perf_counter()

        total_invested = Decimal("0")
        total_current_value = Decimal("0")

        holding_results = []

        for holding in holdings:

            current_price = (
                market_data
                .get(holding.coin_id, {})
                .get("current_price")
            )

            if current_price is None:
                continue

            current_price = Decimal(str(current_price))

            quantity = holding.quantity
            buy_price = holding.buy_price

            invested_value = quantity * buy_price
            current_value = quantity * current_price

            profit_loss = current_value - invested_value

            if invested_value > 0:
                profit_loss_percent = (
                    profit_loss / invested_value
                ) * Decimal("100")
            else:
                profit_loss_percent = Decimal("0")

            total_invested += invested_value
            total_current_value += current_value

            holding_results.append(
                {
                    "id": holding.id,
                    "coin_id": holding.coin_id,
                    "coin_name": holding.coin_name,
                    "symbol": holding.symbol,

                    "quantity": str(holding.quantity),
                    "buy_price": str(holding.buy_price),
                    "current_price": str(current_price),

                    "invested_value": round(invested_value, 2),
                    "current_value": round(current_value, 2),
                    "profit_loss": round(profit_loss, 2),
                    "profit_loss_percent": round(
                        profit_loss_percent, 2
                    ),
                }
            )

        # ---------------------------------------------
        # Overall portfolio P/L
        # ---------------------------------------------

        total_profit_loss = (
            total_current_value - total_invested
        )

        if total_invested > 0:
            total_profit_loss_percent = (
                total_profit_loss / total_invested
            ) * Decimal("100")
        else:
            total_profit_loss_percent = Decimal("0")

        # ---------------------------------------------
        # Allocation percentages
        # ---------------------------------------------

        for holding in holding_results:

            current_value = Decimal(
                str(holding["current_value"])
            )

            if total_current_value > 0:
                allocation = (
                    current_value / total_current_value
                ) * Decimal("100")
            else:
                allocation = Decimal("0")

            holding["allocation_percent"] = round(
                allocation, 2
            )

        # ---------------------------------------------
        # Portfolio concentration analysis
        # ---------------------------------------------

        concentration_analysis = (
            analyze_portfolio_concentration(
                holding_results
            )
        )

        # ---------------------------------------------
        # Portfolio diversification analysis
        # ---------------------------------------------

        diversification_analysis = (
            analyze_portfolio_diversification(
                holding_results
            )
        )

        # ---------------------------------------------
        # Overall portfolio risk
        # ---------------------------------------------

        overall_risk_analysis = calculate_portfolio_risk(
            concentration_analysis,
            diversification_analysis,
            total_profit_loss_percent
        )

        # ---------------------------------------------
        # Individual asset risk analysis
        # Concurrent market-risk fetching
        # ---------------------------------------------

        risk_start = time.perf_counter()

        asset_risk_analysis = []

        unique_coin_ids = list({
            holding["coin_id"]
            for holding in holding_results
        })

        market_risk_results = {}

        if unique_coin_ids:

            worker_count = min(
                len(unique_coin_ids),
                6
            )

            with ThreadPoolExecutor(
                max_workers=worker_count
            ) as executor:

                risk_tasks = {
                    executor.submit(
                        get_crypto_market_risk,
                        coin_id,
                        "30"
                    ): coin_id
                    for coin_id in unique_coin_ids
                }

                # Collect results as each request finishes
                for future in as_completed(risk_tasks):

                    coin_id = risk_tasks[future]

                    try:
                        market_risk_results[coin_id] = (
                            future.result()
                        )

                    except Exception as error:
                        print(
                            f"[ERROR] Portfolio risk for "
                            f"{coin_id}: {error}"
                        )

                        market_risk_results[coin_id] = {}

        print(
            f"[PERF] Market risk fetching: "
            f"{time.perf_counter() - risk_start:.2f} seconds"
        )

        # ---------------------------------------------
        # Calculate asset-specific risk
        # ---------------------------------------------

        for holding in holding_results:

            coin_id = holding.get("coin_id")

            market_risk_result = market_risk_results.get(
                coin_id,
                {}
            )

            market_risk_data = None

            if market_risk_result.get("status") == "success":

                market_risk_data = market_risk_result.get(
                    "data"
                )

            asset_risk = analyze_asset_risk(
                holding,
                market_risk_data
            )

            asset_risk_analysis.append(asset_risk)

        # ---------------------------------------------
        # Rank assets by individual risk
        # ---------------------------------------------

        asset_risk_ranking = rank_asset_risk(
            asset_risk_analysis
        )

        risk_contributors = calculate_risk_contributors(
            asset_risk_analysis
        )

        portfolio_health = calculate_portfolio_health_score(
            overall_risk_analysis,
            diversification_analysis,
            total_profit_loss_percent
        )

        portfolio_insights = generate_portfolio_insights(
            concentration_analysis,
            diversification_analysis,
            overall_risk_analysis,
            asset_risk_ranking,
            risk_contributors,
            portfolio_health,
            total_profit_loss_percent
        )

        portfolio_recommendation = generate_portfolio_recommendation(
            concentration_analysis,
            diversification_analysis,
            overall_risk_analysis,
            risk_contributors,
            portfolio_health,
            total_profit_loss_percent
        )

        print(
            f"[PERF] Portfolio calculations: "
            f"{time.perf_counter() - calculation_start:.2f} seconds"
        )

        # ---------------------------------------------
        # Total execution time
        # ---------------------------------------------

        print(
            f"[PERF] Total Portfolio Summary: "
            f"{time.perf_counter() - request_start:.2f} seconds"
        )

        print("===================================================\n")

        # ---------------------------------------------
        # Final response
        # ---------------------------------------------

        return Response(
            {
                "status": "success",

                "portfolio": {
                    "id": portfolio.id,
                    "name": portfolio.name
                },

                "summary": {
                    "total_invested": round(
                        total_invested, 2
                    ),

                    "current_value": round(
                        total_current_value, 2
                    ),

                    "profit_loss": round(
                        total_profit_loss, 2
                    ),

                    "profit_loss_percent": round(
                        total_profit_loss_percent, 2
                    )
                },

                "risk_analysis": {
                    "concentration": concentration_analysis,
                    "diversification": diversification_analysis,
                    "overall_risk": overall_risk_analysis,
                    "assets": asset_risk_analysis,
                    "asset_ranking": asset_risk_ranking,
                    "risk_contributors": risk_contributors,
                    "portfolio_health": portfolio_health,
                    "portfolio_insights": portfolio_insights,
                    "portfolio_recommendation": portfolio_recommendation
                },

                "holdings": holding_results
            },

            status=status.HTTP_200_OK
        )

class PortfolioPerformanceHistoryView(generics.ListAPIView):

    serializer_class = PortfolioPerformanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        portfolio_id = self.kwargs["portfolio_id"]

        return PortfolioPerformance.objects.filter(
            portfolio_id=portfolio_id,
            portfolio__user=self.request.user
        ).order_by("recorded_at")

    def list(self, request, *args, **kwargs):

        queryset = self.get_queryset()

        serializer = self.get_serializer(
            queryset,
            many=True
        )

        return Response(
            {
                "status": "success",
                "count": queryset.count(),
                "data": serializer.data
            }
        )


class PortfolioAnalyticsView(generics.GenericAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, portfolio_id):

        from .services import (
            calculate_portfolio_performance,
            calculate_portfolio_risk,
            calculate_portfolio_historical_volatility,
            calculate_portfolio_max_drawdown,
            calculate_portfolio_risk_trend,
            calculate_portfolio_risk_contributors,
            calculate_portfolio_health_score,
        )

        try:
            portfolio = Portfolio.objects.get(
                id=portfolio_id,
                user=request.user
            )

        except Portfolio.DoesNotExist:
            return Response(
                {
                    "status": "error",
                    "message": "Portfolio not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # ---------------------------------------------
        # Current portfolio performance
        # ---------------------------------------------

        performance = calculate_portfolio_performance(
            portfolio
        )

        if performance.get("status") != "success":
            return Response(
                performance,
                status=status.HTTP_400_BAD_REQUEST
            )

        # ---------------------------------------------
        # Current portfolio risk
        # ---------------------------------------------

        risk = calculate_portfolio_risk(
            portfolio
        )

        if risk.get("status") != "success":
            return Response(
                risk,
                status=status.HTTP_400_BAD_REQUEST
            )

        # ---------------------------------------------
        # Portfolio risk contributors
        # ---------------------------------------------

        risk_contributors = (
            calculate_portfolio_risk_contributors(
                portfolio
            )
        )

        if risk_contributors.get("status") != "success":
            return Response(
                risk_contributors,
                status=status.HTTP_400_BAD_REQUEST
            )

        health_score = calculate_portfolio_health_score(
            portfolio
        )

        if health_score.get("status") != "success":
            return Response(
                health_score,
                status=status.HTTP_400_BAD_REQUEST
            )

        # ---------------------------------------------
        # Historical portfolio volatility
        # ---------------------------------------------

        historical_volatility = (
            calculate_portfolio_historical_volatility(
                portfolio
            )
        )

        # ---------------------------------------------
        # Maximum portfolio drawdown
        # ---------------------------------------------

        maximum_drawdown = (
            calculate_portfolio_max_drawdown(
                portfolio
            )
        )

        # ---------------------------------------------
        # Portfolio risk trend
        # ---------------------------------------------

        risk_trend = calculate_portfolio_risk_trend(
            portfolio
        )

        # ---------------------------------------------
        # Portfolio performance history
        # ---------------------------------------------

        history = PortfolioPerformance.objects.filter(
            portfolio=portfolio
        ).order_by("recorded_at")

        history_serializer = PortfolioPerformanceSerializer(
            history,
            many=True
        )

        # ---------------------------------------------
        # Final response
        # ---------------------------------------------

        return Response(
            {
                "status": "success",

                "portfolio": {
                    "id": portfolio.id,
                    "name": portfolio.name,
                    "description": portfolio.description,
                },

                "performance": {
                    "total_invested": performance[
                        "total_invested"
                    ],

                    "total_value": performance[
                        "total_value"
                    ],

                    "profit_loss": performance[
                        "profit_loss"
                    ],

                    "profit_loss_percentage": performance[
                        "profit_loss_percentage"
                    ],
                },

                "holdings": performance[
                    "holding_breakdown"
                ],

                "risk": {
                    **risk["data"],

                    "historical_volatility": (
                        historical_volatility
                    ),

                    "maximum_drawdown": (
                        maximum_drawdown
                    ),

                    "risk_trend": risk_trend,

                    "risk_contributors": (
                        risk_contributors
                    ),

                    "health": health_score,
                },

                "performance_history": (
                    history_serializer.data
                ),
            },

            status=status.HTTP_200_OK
        )


class PortfolioInsightsView(generics.GenericAPIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, portfolio_id):

        from .insights import generate_portfolio_insights

        try:
            portfolio = Portfolio.objects.get(
                id=portfolio_id,
                user=request.user
            )

        except Portfolio.DoesNotExist:
            return Response(
                {
                    "status": "error",
                    "message": "Portfolio not found."
                },
                status=status.HTTP_404_NOT_FOUND
            )

        result = generate_portfolio_insights(
            portfolio
        )

        if result.get("status") != "success":
            return Response(
                result,
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            result,
            status=status.HTTP_200_OK
        )
