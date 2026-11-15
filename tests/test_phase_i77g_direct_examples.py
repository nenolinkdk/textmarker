from pathlib import Path
import pytest
from textmarker.terminology.csv_io import import_bundled_examples
from textmarker.terminology.repository import Concept, TerminologyRepository
from textmarker.terminology.fsm import TerminologyFSM, TerminologyState

EXAMPLE=Path(__file__).parents[1]/'data'/'examples'/'terminology_import.csv'

def test_direct_examples_are_idempotent_and_support_partial_data(tmp_path):
    repo=TerminologyRepository(tmp_path/'terms.sqlite')
    first=import_bundled_examples(repo,EXAMPLE); second=import_bundled_examples(repo,EXAMPLE)
    assert (first['added_terms'],first['added_concepts'])==(5,5)
    assert second['existing'] and len(repo.search())==5

def test_example_id_conflict_is_atomic(tmp_path):
    repo=TerminologyRepository(tmp_path/'terms.sqlite'); repo.create_concept(Concept('CON001',definition='user'))
    with pytest.raises(ValueError,match='konflikt'):
        import_bundled_examples(repo,EXAMPLE)
    assert len(repo.search())==0

def test_fsm_has_safe_loading_and_error_recovery():
    fsm=TerminologyFSM(); assert fsm.state is TerminologyState.EMPTY
    fsm.transition(TerminologyState.LOADING); fsm.transition(TerminologyState.ERROR); fsm.transition(TerminologyState.READY)
