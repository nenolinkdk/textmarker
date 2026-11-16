from pathlib import Path
import pytest
from textmarker.comparison import CompareStatus, compare_csv_files

ROOT=Path(__file__).parents[1] / 'data' / 'comparison_examples'

def test_terminology_statuses_and_ambiguous_duplicates(tmp_path):
    result=compare_csv_files(ROOT/'terminology_a.csv',ROOT/'terminology_b.csv')
    assert (result.added,result.removed,result.modified,result.unchanged)==(1,1,1,2)
    assert any(item.status==CompareStatus.MODIFIED and 'definition' in item.changed_fields for item in result.results)
    duplicate=tmp_path/'duplicate.csv'; duplicate.write_text((ROOT/'terminology_b.csv').read_text(encoding='utf-8')+'C8,T8b,da,Hej,Other,,,,,\n',encoding='utf-8')
    assert compare_csv_files(ROOT/'terminology_a.csv',duplicate).ambiguous == 1

def test_rule_and_wordlist_changes_are_compared_by_existing_schema():
    rules=compare_csv_files(ROOT/'rules_a.csv',ROOT/'rules_b.csv'); words=compare_csv_files(ROOT/'wordlist_a.csv',ROOT/'wordlist_b.csv')
    assert rules.file_type=='rules' and rules.modified >= 1 and rules.added==1 and rules.removed==1
    assert words.file_type=='wordlist' and words.modified >= 1 and words.added==1 and words.removed==1

def test_unicode_case_language_and_order_are_deterministic(tmp_path):
    first=compare_csv_files(ROOT/'wordlist_a.csv',ROOT/'wordlist_b.csv'); second=compare_csv_files(ROOT/'wordlist_a.csv',ROOT/'wordlist_b.csv')
    assert first.results==second.results
    assert any(item.key[0]=='da' for item in first.results)

def test_invalid_mixed_type_empty_and_encoding_are_rejected(tmp_path):
    with pytest.raises(ValueError): compare_csv_files(ROOT/'terminology_a.csv',ROOT/'rules_a.csv')
    empty=tmp_path/'empty.csv'; empty.write_text('expression,language,frequency\n',encoding='utf-8')
    assert compare_csv_files(empty,empty).unchanged == 0
    bad=tmp_path/'bad.csv'; bad.write_bytes(b'\xff\xfe')
    with pytest.raises(ValueError): compare_csv_files(bad,bad)
