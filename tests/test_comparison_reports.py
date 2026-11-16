from pathlib import Path
from textmarker.comparison import compare_csv_files
from textmarker.comparison.reports import export_csv_report, export_html_report

ROOT=Path(__file__).parents[1] / 'data' / 'comparison_examples'

def test_reports_export_full_result_and_escape_html(tmp_path):
    summary=compare_csv_files(ROOT/'terminology_a.csv',ROOT/'terminology_b.csv')
    csv_path=export_csv_report(summary,tmp_path/'report.csv'); html_path=export_html_report(summary,tmp_path/'report.html','<A.csv','B&.csv')
    assert csv_path.read_bytes().startswith(b'\xef\xbb\xbf')
    text=html_path.read_text(encoding='utf-8'); assert '&lt;A.csv' in text and 'B&amp;.csv' in text and '<script' not in text
    assert all(status in text for status in ('ADDED','REMOVED','MODIFIED','UNCHANGED'))
    assert "{'" not in text
