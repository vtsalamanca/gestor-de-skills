"""Budget decisions from actual provider counters or explicit character budgets."""
from .context_packet import build_context
def budget_status(*,used=None,window=None,reserved=None,chars=None,char_limit=None):
 def integer(v):return type(v) is int and v>=0
 if any(v is not None and not integer(v) for v in (used,window,reserved,chars,char_limit)):raise ValueError("invalid measurement")
 if window==0 or char_limit==0:raise ValueError("invalid capacity")
 if used is not None and window is not None and reserved is not None:
  remaining=max(0,window-used)
  return {"unit":"tokens","remaining":remaining,"reserve":reserved,"state":"compact_or_stop" if remaining<reserved else "within_budget","native":True}
 if chars is not None and char_limit is not None:
  return {"unit":"characters","remaining":max(0,char_limit-chars),"state":"compact_or_stop" if chars>char_limit else "within_character_budget","native":False,"token_headroom":None}
 return {"unit":None,"state":"unknown","native":False,"token_headroom":None}
def compact(project,revision,records,budget):
 result=build_context(project,revision,records,budget)
 result["action"]="recover_essential_before_continuing" if result["state"]=="incomplete" else "review_packet"
 return result
