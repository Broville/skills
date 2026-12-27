import json,unittest
from pathlib import Path
from unittest.mock import patch
import inspect_pr_checks as f
ROOT=Path('.')
def result(obj,code=0):return f.GhResult(code,json.dumps(obj),'')
class CheckTests(unittest.TestCase):
    def test_pending_json_not_failure(self):
        with patch.object(f,'run_gh_command',return_value=result([{'bucket':'pending','name':'x'}],8)):
            checks=f.fetch_checks('1',ROOT);self.assertEqual(checks[0]['bucket'],'pending');self.assertFalse(f.is_failing(checks[0]))
    def test_failure_json_kept(self):
        with patch.object(f,'run_gh_command',return_value=result([{'bucket':'fail','name':'x'}],1)):
            checks=f.fetch_checks('1',ROOT);self.assertTrue(f.is_failing(checks[0]))
    def test_explicit_cross_repository_pr_refused(self):
        with patch.object(f,'run_gh_command',return_value=result({'url':'https://github.com/wrong/repo/pull/1','number':1})),patch.object(f,'fetch_repo_slug',return_value='owner/repo'):
            self.assertIsNone(f.resolve_pr('https://github.com/wrong/repo/pull/1',ROOT))
    def test_external_actions_lookalike_not_fetched(self):
        with patch.object(f,'fetch_repo_slug',return_value='owner/repo'),patch.object(f,'run_gh_command',return_value=result({'url':'https://github.com/owner/repo'})),patch.object(f,'fetch_run_metadata') as metadata:
            report=f.analyze_check({'link':'https://evil.example/owner/repo/actions/runs/123/job/456'},ROOT,20,5)
            self.assertEqual(report['status'],'external');metadata.assert_not_called()
if __name__=='__main__':unittest.main()
