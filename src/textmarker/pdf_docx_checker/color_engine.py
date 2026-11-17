"""Isolated DOCX run-shading engine.

This module deliberately knows nothing about Word comments or analysis. It
only applies deterministic direct run shading to requested text spans.
"""
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
QC_NS='urn:nenolink:textmarker'

COLORS = {
    'MISSING_TEXT': 'FF99CC',
    'CHANGED_TEXT': 'F4B183',
    'EXTRA_TEXT': 'FFF2CC',
    'REPEATED_TEXT': 'D9B3FF',
}
WORD_HIGHLIGHT = {
    'MISSING_TEXT': 'magenta',
    'CHANGED_TEXT': 'darkYellow',
    'EXTRA_TEXT': 'yellow',
    'REPEATED_TEXT': 'cyan',
}

# Higher priority wins when two requested spans resolve to the same run.
DEFAULT_PRIORITY = {'MISSING_TEXT': 40, 'CHANGED_TEXT': 30, 'EXTRA_TEXT': 20, 'REPEATED_TEXT': 10}

def shade_run(run, fill):
    """Apply only direct shading, preserving all unrelated run properties."""
    props = run._r.get_or_add_rPr()
    for tag in ('w:highlight', 'w:shd'):
        for old in list(props.findall(qn(tag))):
            props.remove(old)
    node = OxmlElement('w:shd')
    node.set(qn('w:val'), 'clear')
    node.set(qn('w:color'), 'auto')
    node.set(qn('w:fill'), fill)
    props.append(node)

def highlight_run(run, color_name):
    """Apply a persistent Word highlight while preserving unrelated rPr."""
    props = run._r.get_or_add_rPr()
    for tag in ('w:highlight', 'w:shd'):
        for old in list(props.findall(qn(tag))):
            props.remove(old)
    node = OxmlElement('w:highlight')
    node.set(qn('w:val'), color_name)
    props.append(node)
    props.set(f'{{{QC_NS}}}generated', '1')

def apply_color_operations(document, operations, priorities=None):
    """Apply operations of ``paragraph``, ``text``, ``category`` and optional ``priority``.

    Returns finding IDs that received the visible color. Matching is exact at
    run level; an already claimed run is assigned to the highest-priority
    operation and lower-priority overlaps remain available to reports.
    """
    priorities = priorities or DEFAULT_PRIORITY
    claimed = {}
    applied = []
    for op in operations:
        paragraph_no = op.get('paragraph')
        if not paragraph_no or not (1 <= paragraph_no <= len(document.paragraphs)):
            continue
        category = op.get('category')
        fill = op.get('fill') or COLORS.get(category)
        needle = (op.get('text') or '').strip()
        if not fill or not needle:
            continue
        priority = op.get('priority', priorities.get(category, 0))
        for run in document.paragraphs[paragraph_no - 1].runs:
            if needle not in run.text:
                continue
            key = run._r
            previous = claimed.get(key)
            if previous is not None and previous[0] >= priority:
                continue
            highlight_run(run, WORD_HIGHLIGHT.get(category, 'yellow'))
            claimed[key] = (priority, op.get('finding_id'))
            if op.get('finding_id') not in applied:
                applied.append(op.get('finding_id'))
    return applied
