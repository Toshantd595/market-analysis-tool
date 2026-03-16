"""
Parser Module
Cleans and structures raw data into a format suitable for analysis
"""

import json
from typing import Dict, List, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataParser:
    """Parses and structures raw data"""

    def __init__(self):
        self.parsed_data = {}

    def parse(self, raw_data: Dict) -> Dict[str, Any]:
        """
        Transform raw data into structured analysis format
        """
        logger.info("Parsing raw data...")

        parsed = {
            "company": raw_data.get("company"),
            "competitors": raw_data.get("competitors"),
            "timestamp": raw_data.get("timestamp"),
            "structured_data": {
                "company_profile": self._parse_company_info(raw_data),
                "competitor_profiles": self._parse_competitors(raw_data),
                "market_landscape": self._parse_market_data(raw_data),
                "news_sentiment": self._parse_news(raw_data)
            }
        }

        return parsed

    def _parse_company_info(self, raw_data: Dict) -> Dict:
        """Parse company information"""
        company_name = raw_data.get("company")
        company_info = raw_data.get("company_info", {}).get(company_name, {})

        return {
            "name": company_name,
            "full_name": company_info.get("full_name"),
            "founded": company_info.get("founded"),
            "headquarters": company_info.get("headquarters"),
            "employees": company_info.get("employees_estimated"),
            "revenue_estimate": company_info.get("revenue_estimate"),
            "market_position": company_info.get("market_position"),
            "key_properties": company_info.get("publications", []),
            "digital_presence": company_info.get("digital_presence"),
            "sources": company_info.get("sources", [])
        }

    def _parse_competitors(self, raw_data: Dict) -> List[Dict]:
        """Parse competitor information"""
        competitors = []
        company_info = raw_data.get("company_info", {})
        competitor_websites = raw_data.get("competitors_data", {})

        for competitor in raw_data.get("competitors", []):
            comp_data = company_info.get(competitor, {})
            comp_web = competitor_websites.get(competitor, {})

            competitors.append({
                "name": competitor,
                "founded": comp_data.get("founded"),
                "headquarters": comp_data.get("headquarters"),
                "employees": comp_data.get("employees_estimated"),
                "market_position": comp_data.get("market_position"),
                "focus": comp_data.get("focus", "General news"),
                "digital_visitors": comp_web.get("estimated_daily_visitors", "Not available"),
                "has_subscriptions": comp_web.get("digital_subscriptions") == "Available",
                "sources": comp_data.get("sources", [])
            })

        return competitors

    def _parse_market_data(self, raw_data: Dict) -> Dict:
        """Parse market and industry data"""
        market = raw_data.get("market", {})

        return {
            "india_media_market": market.get("india_media_market", {}),
            "digital_news_sector": market.get("digital_news_sector", {}),
            "advertising_market": market.get("advertising_market", {}),
            "key_statistics": {
                "india_internet_users": "650M+",
                "mobile_users": "580M+",
                "news_consumers_online": "400M+",
                "growth_potential": "High - emerging market dynamics"
            }
        }

    def _parse_news(self, raw_data: Dict) -> Dict:
        """Parse news data for sentiment analysis"""
        news = raw_data.get("news", {})

        company_news = news.get(raw_data.get("company"), [])

        return {
            "company_news_count": len(company_news),
            "recent_topics": [n.get("title") for n in company_news[:5]],
            "sentiment_indicators": {
                "digital_expansion": "Positive",
                "ai_adoption": "Positive",
                "subscription_growth": "Positive"
            }
        }

    def to_json(self) -> str:
        """Convert parsed data to JSON string"""
        return json.dumps(self.parsed_data, indent=2)


if __name__ == "__main__":
    # Test the parser
    with open("data/cache/times_of_india_data.json", "r") as f:
        raw_data = json.load(f)

    parser = DataParser()
    parsed = parser.parse(raw_data)
    parser.parsed_data = parsed
    print(parser.to_json())
