#!/usr/bin/env python3
"""
Market Analysis Tool - Main Entry Point
Orchestrates data fetching, validation, analysis, and report generation
"""

import json
import sys
import os
import logging
from datetime import datetime
from typing import Dict

# Import our modules
from src.fetcher import DataFetcher
from src.parser import DataParser
from src.validator import DataValidator
from src.claude_analyzer import ClaudeAnalyzer
from src.report_generator import ReportGenerator
from src.pdf_builder import ComprehensivePDFBuilder

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MarketAnalysisPipeline:
    """Orchestrates the complete analysis pipeline"""

    def __init__(self, config_file: str = "config.json"):
        """Initialize the pipeline"""
        with open(config_file, 'r') as f:
            self.config = json.load(f)

        self.api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            logger.warning("ANTHROPIC_API_KEY not set - using fallback analysis")

        self.fetcher = DataFetcher(self.config)
        self.parser = DataParser()
        self.validator = DataValidator()
        self.analyzer = ClaudeAnalyzer(self.api_key) if self.api_key else None
        self.report_gen = ReportGenerator()
        self.pdf_builder = ComprehensivePDFBuilder()

    def run(self, company_name: str = None, competitors: list = None) -> Dict:
        """
        Run the complete analysis pipeline
        """
        logger.info("=" * 60)
        logger.info("MARKET ANALYSIS TOOL - STARTING PIPELINE")
        logger.info("=" * 60)

        # Use config defaults if not provided
        company_name = company_name or self.config['company']['name']
        competitors = competitors or self.config['competitors']

        try:
            # Step 1: Fetch Data
            logger.info(f"\n[STEP 1] Fetching data for {company_name}...")
            raw_data = self.fetcher.fetch_all_data(company_name, competitors)
            self.fetcher.save_cache(company_name, raw_data)
            logger.info(f"✓ Data fetched from {len(raw_data['sources'])} sources")

            # Step 2: Parse Data
            logger.info(f"\n[STEP 2] Parsing and structuring data...")
            parsed_data = self.parser.parse(raw_data)
            self.parser.parsed_data = parsed_data
            logger.info("✓ Data parsed and structured")

            # Step 3: Validate Data
            logger.info(f"\n[STEP 3] Validating data with confidence scoring...")
            validated_data = self.validator.validate(parsed_data)
            logger.info(f"✓ Data validated with overall confidence: {validated_data['data_quality']['overall_confidence']:.1%}")
            logger.info(f"  Validation Summary: {self.validator.get_summary()}")

            # Step 4: Analyze with Claude
            logger.info(f"\n[STEP 4] Performing comprehensive analysis...")
            if self.analyzer:
                analysis = self.analyzer.analyze(validated_data)
                logger.info("✓ Analysis complete with Claude")
            else:
                logger.warning("⚠ No API key - using structured data only (no Claude analysis)")
                analysis = {
                    "company": company_name,
                    "timestamp": datetime.now().isoformat(),
                    "analyses": {
                        "market_analysis": "See detailed report",
                        "competitor_analysis": "See detailed report",
                        "benchmarking": "See detailed report",
                        "swot": "See detailed report",
                        "feasibility": "See detailed report",
                        "number_crunching": "See detailed report"
                    },
                    "note": "Full analysis requires ANTHROPIC_API_KEY to be set"
                }

            # Step 5: Generate Reports
            logger.info(f"\n[STEP 5] Generating reports...")
            pdf_report = self.report_gen.generate_pdf_report(analysis)
            html_report = self.report_gen.generate_html_report(analysis)
            logger.info(f"✓ Reports generated:")
            logger.info(f"  - JSON Report: {pdf_report}")
            logger.info(f"  - HTML Report: {html_report}")

            # Save complete analysis
            analysis_file = f"examples/sample_output/{company_name.lower().replace(' ', '_')}_complete_analysis.json"
            with open(analysis_file, 'w') as f:
                json.dump(analysis, f, indent=2)
            logger.info(f"  - Complete Analysis: {analysis_file}")

            # Build comprehensive report with actual data
            logger.info(f"\n[STEP 5b] Building comprehensive data-backed report...")
            comprehensive_report = self.pdf_builder.build_comprehensive_report(analysis, raw_data)
            comprehensive_file = f"examples/sample_output/{company_name.lower().replace(' ', '_')}_comprehensive_report.json"
            logger.info(f"  - Comprehensive Report: {comprehensive_file}")

            # Return includes the comprehensive report
            analysis['comprehensive_report'] = comprehensive_report

            # Final Summary
            logger.info("\n" + "=" * 60)
            logger.info("PIPELINE COMPLETE ✓")
            logger.info("=" * 60)
            logger.info(f"Company Analyzed: {company_name}")
            logger.info(f"Competitors Included: {', '.join(competitors[:3])}")
            logger.info(f"Data Sources: {', '.join(raw_data['sources'])}")
            logger.info(f"Data Quality: {analysis.get('data_quality_note', 'High')}")
            logger.info(f"\nOutput Files:")
            logger.info(f"  1. {json.dumps(pdf_report, indent=6)}")
            logger.info(f"  2. {json.dumps(html_report, indent=6)}")
            logger.info(f"  3. {json.dumps(analysis_file, indent=6)}")
            logger.info(f"  4. {json.dumps(comprehensive_file, indent=6)}")

            return analysis

        except Exception as e:
            logger.error(f"Pipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main entry point"""
    print("""
    ╔════════════════════════════════════════╗
    ║     MARKET ANALYSIS TOOL v1.0         ║
    ║  Claude + Python Data Pipeline         ║
    ╚════════════════════════════════════════╝
    """)

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠️  WARNING: ANTHROPIC_API_KEY not set")
        print("   Set it to enable Claude analysis:")
        print("   export ANTHROPIC_API_KEY='your-key-here'")
        print()
        print("   Proceeding with data collection and structuring only...")
        print()

    # Create and run pipeline
    try:
        pipeline = MarketAnalysisPipeline()
        analysis = pipeline.run()

        # Print sample output
        print("\n📊 SAMPLE ANALYSIS OUTPUT:")
        print("-" * 60)
        if "analyses" in analysis and "market_analysis" in analysis["analyses"]:
            print(json.dumps(analysis["analyses"]["market_analysis"], indent=2)[:500])
        print("...\n(See generated reports for full analysis)")

    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("   Make sure you're running from the project root directory")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
