from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


# --------------------------------
# Create Sentiment Analyzer
# --------------------------------

analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(text):
    """
    Analyze the sentiment of a single piece of text.
    """

    if not text or not text.strip():
        return {
            "sentiment": "Neutral",
            "score": 0.0
        }

    scores = analyzer.polarity_scores(text)

    compound_score = scores["compound"]

    # --------------------------------
    # Classify Sentiment
    # --------------------------------

    if compound_score >= 0.05:

        sentiment = "Positive"

    elif compound_score <= -0.05:

        sentiment = "Negative"

    else:

        sentiment = "Neutral"

    return {
        "sentiment": sentiment,
        "score": round(
            compound_score,
            4
        )
    }

def analyze_news_sentiment(articles):
    """
    Analyze sentiment across multiple news articles.
    """

    if not articles:
        return {
            "overall_sentiment": "Neutral",
            "sentiment_score": 0.0,
            "positive": 0,
            "neutral": 0,
            "negative": 0,
            "articles": []
        }

    positive_count = 0
    neutral_count = 0
    negative_count = 0

    total_score = 0.0

    analyzed_articles = []

    for article in articles:

        title = article.get(
            "title",
            ""
        )

        description = article.get(
            "description",
            ""
        )

        # Combine title and description
        text = f"{title}. {description}"

        sentiment_result = analyze_sentiment(
            text
        )

        sentiment = sentiment_result[
            "sentiment"
        ]

        score = sentiment_result[
            "score"
        ]

        # --------------------------------
        # Count Sentiments
        # --------------------------------

        if sentiment == "Positive":

            positive_count += 1

        elif sentiment == "Negative":

            negative_count += 1

        else:

            neutral_count += 1

        total_score += score

        # --------------------------------
        # Store Article Result
        # --------------------------------

        analyzed_articles.append({

            "title": title,

            "description": description,

            "url": article.get(
                "url",
                ""
            ),

            "published_at": article.get(
                "published_at",
                ""
            ),

            "source": article.get(
                "source",
                ""
            ),

            "sentiment": sentiment,

            "score": score
        })

    # --------------------------------
    # Average Sentiment Score
    # --------------------------------

    average_score = (
        total_score /
        len(articles)
    )

    # --------------------------------
    # Overall Sentiment
    # --------------------------------

    if average_score >= 0.05:

        overall_sentiment = "Positive"

    elif average_score <= -0.05:

        overall_sentiment = "Negative"

    else:

        overall_sentiment = "Neutral"

    # --------------------------------
    # Final Result
    # --------------------------------

    return {

        "overall_sentiment": overall_sentiment,

        "sentiment_score": round(
            average_score,
            4
        ),

        "positive": positive_count,

        "neutral": neutral_count,

        "negative": negative_count,

        "articles": analyzed_articles
    }