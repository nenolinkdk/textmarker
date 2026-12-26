from pathlib import Path
import inspect

from textmarker.pdf_docx_checker.runtime import analyze_runtime
from textmarker.ui.pdf_docx_quality_window import _Worker


def test_gui_worker_uses_authoritative_runtime_pipeline():
    source = inspect.getsource(_Worker.run)
    assert 'analyze_runtime' in source
    assert 'analyze_documents' not in source
    assert 'create_marked_docx_with_status' not in source


def test_runtime_pipeline_on_example_pair():
    root = Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'
    result = analyze_runtime(root / 'pdf_docx_example_original.pdf', root / 'pdf_docx_example_converted.docx')
    assert result.alignments
    assert len(result.display_findings) == len(result.text_findings) + len(result.structural_findings)
    assert all(f.confidence == 'documented' for f in (*result.text_findings, *result.structural_findings))


def test_worker_done_signal_accepts_single_runtime_result():
    root = Path(__file__).parents[1] / 'data' / 'pdf_docx_examples'
    worker = _Worker(str(root / 'pdf_docx_example_original.pdf'), str(root / 'pdf_docx_example_converted.docx'))
    received = []
    worker.done.connect(received.append)
    worker.run()
    assert len(received) == 1
    assert received[0].alignments
