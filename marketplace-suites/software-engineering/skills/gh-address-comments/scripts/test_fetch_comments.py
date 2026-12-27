import unittest
from unittest.mock import patch
import fetch_comments as f

class FetchCommentsTests(unittest.TestCase):
    def test_explicit_url_uses_base_repo(self):
        with patch.object(f,'run_json',return_value={'url':'https://github.com/base/repo/pull/17','number':17,'title':'t','state':'OPEN'}) as run:
            self.assertEqual(f.resolve_pr('https://github.com/base/repo/pull/17')[:4],('github.com','base','repo',17))
            self.assertIn('https://github.com/base/repo/pull/17',run.call_args.args[0])
    def test_pagination_deduplicates_and_stops(self):
        pages={None:{'nodes':[{'id':'a'}],'pageInfo':{'hasNextPage':True,'endCursor':'next'}},
               'next':{'nodes':[{'id':'a'},{'id':'b'}],'pageInfo':{'hasNextPage':False,'endCursor':None}}}
        self.assertEqual([r['id'] for r in f.read_connection(pages.__getitem__)],['a','b'])
    def test_stalled_page_rejected(self):
        with self.assertRaises(RuntimeError):
            f.read_connection(lambda _: {'nodes':[],'pageInfo':{'hasNextPage':True,'endCursor':'same'}})
    def test_independent_top_level_and_nested_pagination(self):
        ticks=[]
        def mock(host,query,**kw):
            ticks.append((query,kw.get('cursor')))
            def page(items,next_=None):return {'nodes':items,'pageInfo':{'hasNextPage':next_ is not None,'endCursor':next_}}
            if '... on PullRequestReviewThread' in query:
                return {'node':{'comments':page([{'id':'reply2'}])}}
            if 'reviewThreads(first' in query:
                key='reviewThreads'; p=page([{'id':'thread','comments':page([{'id':'reply1'}],'nested')}])
            elif 'reviews(first' in query:
                key='reviews';p=page([{'id':'review'}])
            else:
                key='comments';p=page([{'id':'comment2'}]) if kw.get('cursor') else page([{'id':'comment1'}],'more')
            return {'repository':{'pullRequest':{key:p}}}
        with patch.object(f,'graphql',side_effect=mock):
            v=f.fetch_all('github.com','base','repo',17,{'number':17})
        self.assertEqual(len(v['conversation_comments']),2)
        self.assertEqual(len(v['reviews']),1)
        self.assertEqual(len(v['review_threads'][0]['comments']['nodes']),2)
        self.assertEqual(len(ticks),5)

if __name__ == '__main__':unittest.main()
