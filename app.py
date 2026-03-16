"""
Market Analysis Tool - Web UI
Flask application for interactive market analysis
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from datetime import datetime
from src.fetcher import DataFetcher
from src.parser import DataParser
from src.validator import DataValidator
from src.claude_analyzer import ClaudeAnalyzer
from src.report_generator import ReportGenerator
from src.pdf_builder import ComprehensivePDFBuilder
import threading
import logging

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load configuration
with open('config.json', 'r') as f:
    config = json.load(f)

# Initialize components
fetcher = DataFetcher(config)
parser = DataParser()
validator = DataValidator()
analyzer = ClaudeAnalyzer(config)
report_gen = ReportGenerator(config)
pdf_builder = ComprehensivePDFBuilder()

# Store analysis state
analysis_state = {}


@app.route('/')
def index():
    """Serve the main UI"""
    return render_template('index.html', company=config['company']['name'], competitors=config['competitors'])


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Run analysis and return results"""
    try:
        data = request.json
        company_name = data.get('company', config['company']['name'])
        competitors = data.get('competitors', config['competitors'])

        # Store analysis ID
        analysis_id = f"{company_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        analysis_state[analysis_id] = {'status': 'running', 'progress': 0}

        # Run pipeline in background
        def run_pipeline():
            try:
                # Step 1: Fetch data
                analysis_state[analysis_id]['progress'] = 10
                analysis_state[analysis_id]['step'] = 'Fetching data...'
                raw_data = fetcher.fetch_all_data(company_name, competitors)

                # Step 2: Parse data
                analysis_state[analysis_id]['progress'] = 25
                analysis_state[analysis_id]['step'] = 'Parsing and structuring...'
                parsed_data = parser.parse(raw_data)

                # Step 3: Validate data
                analysis_state[analysis_id]['progress'] = 40
                analysis_state[analysis_id]['step'] = 'Validating data quality...'
                validated_data, validation_report = validator.validate(parsed_data)

                # Step 4: Analyze with Claude
                analysis_state[analysis_id]['progress'] = 55
                analysis_state[analysis_id]['step'] = 'Performing Claude analysis...'
                analysis_results = analyzer.analyze(validated_data)

                # Step 5: Generate reports
                analysis_state[analysis_id]['progress'] = 80
                analysis_state[analysis_id]['step'] = 'Generating reports...'

                # Combine all data
                full_analysis = {
                    'metadata': {
                        'company': company_name,
                        'competitors': competitors,
                        'timestamp': datetime.now().isoformat(),
                        'data_quality': validation_report.get('overall_data_quality', 'Good'),
                        'confidence_score': validation_report.get('overall_confidence', 0.8)
                    },
                    'raw_data': raw_data,
                    'validated_data': validated_data,
                    'analysis': analysis_results,
                    'validation': validation_report
                }

                # Generate JSON report
                report_gen.generate_json_report(company_name, full_analysis)

                # Generate HTML report
                report_gen.generate_html_report(company_name, full_analysis)

                # Generate comprehensive report
                pdf_builder.build_report(company_name, full_analysis)

                analysis_state[analysis_id]['progress'] = 100
                analysis_state[analysis_id]['status'] = 'completed'
                analysis_state[analysis_id]['step'] = 'Complete!'
                analysis_state[analysis_id]['results'] = {
                    'analysis_id': analysis_id,
                    'company': company_name,
                    'timestamp': full_analysis['metadata']['timestamp'],
                    'data_quality': full_analysis['metadata']['data_quality'],
                    'confidence_score': full_analysis['metadata']['confidence_score'],
                    'analysis_summary': analysis_results
                }

                # Save full analysis
                output_dir = f"examples/sample_output/{analysis_id}"
                os.makedirs(output_dir, exist_ok=True)
                with open(f"{output_dir}/full_analysis.json", 'w') as f:
                    json.dump(full_analysis, f, indent=2)

            except Exception as e:
                logger.error(f"Error in pipeline: {e}")
                analysis_state[analysis_id]['status'] = 'error'
                analysis_state[analysis_id]['error'] = str(e)

        # Start pipeline in thread
        thread = threading.Thread(target=run_pipeline)
        thread.start()

        return jsonify({'analysis_id': analysis_id, 'status': 'started'})

    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/status/<analysis_id>')
def get_status(analysis_id):
    """Get analysis progress/status"""
    if analysis_id not in analysis_state:
        return jsonify({'error': 'Analysis not found'}), 404

    state = analysis_state[analysis_id]
    return jsonify({
        'analysis_id': analysis_id,
        'status': state.get('status'),
        'progress': state.get('progress', 0),
        'step': state.get('step', ''),
        'results': state.get('results'),
        'error': state.get('error')
    })


@app.route('/api/report/<analysis_id>/<report_type>')
def get_report(analysis_id, report_type):
    """Download generated report"""
    try:
        if report_type == 'json':
            file_path = f"examples/sample_output/{analysis_id}/full_analysis.json"
        elif report_type == 'html':
            file_path = f"examples/sample_output/{analysis_id}/times_of_india_analysis_report.html"
        elif report_type == 'comprehensive':
            file_path = f"examples/sample_output/{analysis_id}/times_of_india_comprehensive_report.json"
        else:
            return jsonify({'error': 'Unknown report type'}), 400

        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'Report not found'}), 404

    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/config')
def get_config():
    """Get available companies and competitors"""
    return jsonify({
        'company': config['company']['name'],
        'competitors': config['competitors'],
        'apis_configured': {
            'claude': bool(config['apis'].get('claude', {}).get('api_key')),
            'newsapi': bool(config['apis'].get('newsapi', {}).get('api_key')),
            'wikipedia': True,  # Public API
            'alphavantage': bool(config['apis'].get('alpha_vantage', {}).get('api_key'))
        }
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
