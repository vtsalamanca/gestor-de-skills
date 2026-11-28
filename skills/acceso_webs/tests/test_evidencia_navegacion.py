import unittest
from evidencia_navegacion import freshness,assess_receipt,traversal,public_search_receipt,clock_preflight,assess_freshness_with_clock,browser_transition,reconcile_scope_counts,dependent_filter_state,coverage_matrix
NOW="2026-11-25T20:00:00+00:00"
DATE="Wed, 25 Nov 2026 20:00:00 GMT"
class TestFreshness(unittest.TestCase):
 def test_age(self):self.assertEqual(freshness({"Date":DATE,"Age":"500"},NOW),"STALE_AGE")
 def test_recent(self):self.assertEqual(freshness({"Date":DATE,"Age":"0"},NOW),"RECENT_HTTP_EVIDENCE")
 def test_missing(self):self.assertEqual(freshness({"Date":DATE},NOW),"UNKNOWN_CACHE_AGE")
 def test_future(self):self.assertEqual(freshness({"Date":"Wed, 25 Nov 2026 20:09:00 GMT","Age":"0"},NOW),"CLOCK_OR_HEADER_INCONSISTENT")
 def test_hit(self):self.assertEqual(freshness({"Date":DATE,"X-Cache":"HIT"},NOW),"UNKNOWN_CACHE_HIT")
 def test_bad_time(self):self.assertEqual(freshness({"Date":DATE},"bad"),"INVALID_TIME_EVIDENCE")
 def test_block(self):self.assertEqual(assess_receipt({"robots_status":403})["transport"],"STOP_RESTRICTED")
 def test_html_not_permission(self):self.assertEqual(assess_receipt({"state":"html_received","http":200,"visible_chars":300})["permission"],"NOT_CONFIRMED")
 def test_shell(self):self.assertEqual(assess_receipt({"state":"html_received","http":200,"visible_chars":30})["content"],"RENDER_OR_CONTENT_CHECK_REQUIRED")
class TestTraversal(unittest.TestCase):
 def page(self,i,ids,next_url=None,**overrides):
  p={"url":f"https://example.org/p/{i}","fingerprint":str(i),"scope":"X","scope_verified":True,"permission_confirmed":True,"content_verified":True,"freshness":"RECENT_HTTP_EVIDENCE","ids":ids,"next_url":next_url,"terminal_verified":not next_url}
  return dict(p,**overrides)
 def test_chain(self):
  p=[self.page(1,["a"],"https://example.org/p/2"),self.page(2,["b"])]
  self.assertEqual(traversal(p,scope="X",total=2)["state"],"CATALOGUE_COVERAGE_VERIFIED")
  self.assertEqual(traversal(p,scope="X")["state"],"TRAVERSED_KNOWN_CHAIN")
  self.assertEqual(traversal(p,scope="X",total=3)["reason"],"TOTAL_MISMATCH")
 def test_repeated(self):self.assertEqual(traversal([self.page(1,["a"],"https://example.org/p/2"),self.page(2,["b"],fingerprint="1")],scope="X")["reason"],"REPEATED_PAGE")
 def test_next(self):self.assertEqual(traversal([self.page(1,["a"],"https://example.org/p/2")],scope="X")["reason"],"END_NOT_VERIFIED")
 def test_scope(self):self.assertEqual(traversal([self.page(1,["a"],scope_verified=False)],scope="X")["reason"],"SCOPE_NOT_VERIFIED")
 def test_unknown_age(self):self.assertEqual(traversal([self.page(1,["a"],freshness="UNKNOWN_CACHE_AGE")],scope="X")["reason"],"FRESHNESS_NOT_VERIFIED")
 def test_zero(self):
  self.assertEqual(traversal([self.page(1,[])],scope="X",total=0)["reason"],"UNEXPLAINED_EMPTY")
  self.assertEqual(traversal([self.page(1,[],explicit_empty=True)],scope="X",total=0)["state"],"CATALOGUE_COVERAGE_VERIFIED")
 def test_permission(self):self.assertEqual(traversal([self.page(1,["a"],permission_confirmed=False)],scope="X")["reason"],"PERMISSION_NOT_CONFIRMED")
 def test_cross_origin(self):
  self.assertEqual(traversal([self.page(1,["a"],"https://other.org/p/2"),self.page(2,["b"],url="https://other.org/p/2")],scope="X")["reason"],"ORIGIN_CHANGED")
 def test_repeated_ids(self):
  self.assertEqual(traversal([self.page(1,["a"],"https://example.org/p/2"),self.page(2,["a"])],scope="X")["reason"],"REPEATED_IDENTITY_SET")
class TestPublicSearch(unittest.TestCase):
 def receipt(self,**kwargs):
  return public_search_receipt(**dict(dict(http=200,requested={"region":"X"},echoed={"region":"X"},total=1,start=1,end=1,rows_seen=1,terminal_verified=True),**kwargs))
 def test_one(self):self.assertEqual(self.receipt(),"RESULT_RANGE_VERIFIED")
 def test_zero(self):self.assertEqual(self.receipt(total=0,start=0,end=0,rows_seen=0),"EMPTY_RESULT_VERIFIED")
 def test_wrong_scope(self):self.assertEqual(self.receipt(echoed={"region":"Y"}),"FILTERS_NOT_VERIFIED")
 def test_bad_count(self):self.assertEqual(self.receipt(rows_seen=0),"COUNTER_MISMATCH")
 def test_partial(self):self.assertEqual(self.receipt(total=3,terminal_verified=False),"PARTIAL_RESULT_RANGE")
 def test_error(self):self.assertEqual(self.receipt(http=403),"RESULT_NOT_VERIFIED")
class TestClockPreflight(unittest.TestCase):
 def test_inactive(self):self.assertEqual(clock_preflight({"NTP":"no","NTPSynchronized":"no"})["state"],"NTP_INACTIVE")
 def test_active_unsynced(self):self.assertFalse(clock_preflight({"NTP":"yes","NTPSynchronized":"no"})["certify_freshness"])
 def test_enabled_synced(self):self.assertTrue(clock_preflight({"NTP":"yes","NTPSynchronized":"yes"})["certify_freshness"])
 def test_unknown(self):self.assertFalse(clock_preflight({})["certify_freshness"])
 def test_freshness_gate(self):
  self.assertEqual(assess_freshness_with_clock({"Date":DATE,"Age":"0"},NOW,{"NTP":"no","NTPSynchronized":"no"}),"CLOCK_PREFLIGHT_FAILED")
  self.assertEqual(assess_freshness_with_clock({"Date":DATE,"Age":"0"},NOW,{"NTP":"yes","NTPSynchronized":"yes"}),"RECENT_HTTP_EVIDENCE")
class TestBrowserTransition(unittest.TestCase):
 def call(self,**overrides):
  kw=dict(before_url="https://example.org/",after_url="https://example.org/result",allowed_origins=["https://example.org"],requested_scope={"municipality":"X","price":None},observed_scope={"municipality":"X","price":None},result_evidence="explicit_empty",visible_verified=True)
  return browser_transition(**dict(kw,**overrides))
 def test_auto(self):self.assertEqual(self.call(),"RESULT_ROUTE_CHANGED")
 def test_same_page(self):self.assertEqual(self.call(after_url="https://example.org/"),"RESULT_IN_PAGE")
 def test_unexpected_price(self):self.assertEqual(self.call(observed_scope={"municipality":"X","price":150000}),"FILTERS_NOT_VERIFIED")
 def test_no_result(self):self.assertEqual(self.call(result_evidence="unknown"),"RESULT_NOT_VERIFIED")
 def test_hidden(self):self.assertEqual(self.call(visible_verified=False),"RESULT_NOT_RENDERED")
 def test_restricted(self):self.assertEqual(self.call(restricted=True),"STOP_RESTRICTED")
 def test_other_origin(self):self.assertEqual(self.call(after_url="https://outside.org/"),"STOP_UNEXPECTED_ORIGIN")
class TestScopeReconciliation(unittest.TestCase):
 def test_conflicting_zero(self):self.assertEqual(reconcile_scope_counts(declared_total=0,observed_ids=[],suggestion_total=1,explicit_empty=True,terminal_verified=True),"CONFLICTING_COUNTS")
 def test_explicit_zero(self):self.assertEqual(reconcile_scope_counts(declared_total=0,observed_ids=[],explicit_empty=True,terminal_verified=True),"EMPTY_SCOPE_OBSERVED")
 def test_unexplained_zero(self):self.assertEqual(reconcile_scope_counts(declared_total=0,observed_ids=[]),"EMPTY_NOT_VERIFIED")
 def test_count(self):self.assertEqual(reconcile_scope_counts(declared_total=2,observed_ids=["a","b"],terminal_verified=True),"SCOPE_COUNT_RECONCILED")
 def test_duplicates(self):self.assertEqual(reconcile_scope_counts(declared_total=2,observed_ids=["a","a"],terminal_verified=True),"PARTIAL_SCOPE")
 def test_overcount(self):self.assertEqual(reconcile_scope_counts(declared_total=1,observed_ids=["a","b"]),"SCOPE_OR_COUNT_MISMATCH")
 def test_without_end(self):self.assertEqual(reconcile_scope_counts(declared_total=1,observed_ids=["a"]),"PARTIAL_SCOPE")
 def test_parent(self):self.assertEqual(dependent_filter_state(parent_verified=False,child_enabled=False,option_matches=0),"SELECT_PARENT_FIRST")
 def test_disabled(self):self.assertEqual(dependent_filter_state(parent_verified=True,child_enabled=False,option_matches=1),"CHILD_NOT_ENABLED")
 def test_ambiguous(self):self.assertEqual(dependent_filter_state(parent_verified=True,child_enabled=True,option_matches=2),"OPTION_NOT_UNIQUE")
 def test_ready(self):self.assertEqual(dependent_filter_state(parent_verified=True,child_enabled=True,option_matches=1),"SELECTION_READY")
class TestCoverageMatrix(unittest.TestCase):
 def setUp(self):
  self.a=("source","A","homes");self.b=("source","B","homes")
  self.ob={"key":self.a,"evidence":"test:1","scope_verified":True,"terminal_verified":True,"count_verified":True,"details_verified":True,"freshness_verified":True,"permission_confirmed":True}
 def test_no_inference(self):
  r=coverage_matrix([self.a,self.b],[self.ob])
  self.assertEqual((r["observed"],r["complete"]),(1,1));self.assertEqual(r["rows"][1]["state"],"NOT_TESTED")
 def test_partial(self):
  self.assertEqual(coverage_matrix([self.a],[dict(self.ob,details_verified=False)])["complete"],0)
 def test_permission(self):
  self.assertEqual(coverage_matrix([self.a],[dict(self.ob,permission_confirmed=False)])["complete"],0)
 def test_duplicate(self):
  with self.assertRaises(ValueError):coverage_matrix([self.a],[self.ob,self.ob])
 def test_wrong_scope(self):
  with self.assertRaises(ValueError):coverage_matrix([self.b],[self.ob])
 def test_missing_evidence(self):
  with self.assertRaises(ValueError):coverage_matrix([self.a],[dict(self.ob,evidence="")])
if __name__=="__main__":unittest.main()
