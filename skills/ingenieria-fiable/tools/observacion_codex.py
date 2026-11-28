"""Privacy-preserving observation of documented Codex hook payloads.
Opt-in only; never read transcripts or save prompt/tool contents.
"""
import hashlib,hmac,json,re
EVENTS=frozenset(("SessionStart","SessionEnd","PreToolUse","PostToolUse","PreCompact","PostCompact","Stop","Interrupt","SubagentStart","SubagentStop"))
ID=re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
TOOLS=frozenset(("Bash","Read","Write","Edit","Grep","Glob","apply_patch","exec_command","shell_command"))
def pseudonym(value,key):
 if not isinstance(value,str) or not ID.fullmatch(value):raise ValueError("invalid identifier")
 return hmac.new(key,value.encode(),hashlib.sha256).hexdigest()
def normalize(payload,key):
 if not isinstance(key,bytes) or len(key)<32:raise ValueError("local key required")
 if not isinstance(payload,dict) or payload.get("hook_event_name") not in EVENTS:raise ValueError("unsupported event")
 name=payload["hook_event_name"]
 out={"schema":1,"source":"codex_hook","event":name,"session":pseudonym(payload.get("session_id"),key)}
 if "turn_id" in payload:out["turn"]=pseudonym(payload["turn_id"],key)
 if name in ("PreToolUse","PostToolUse"):
  tool=payload.get("tool_name")
  out["tool"]=tool if isinstance(tool,str) and tool in TOOLS else "other"
  if "tool_use_id" in payload:out["tool_use"]=pseudonym(payload["tool_use_id"],key)
 if name=="Stop":
  if type(payload.get("stop_hook_active")) is not bool:raise ValueError("missing stop state")
  out["reentry"]=payload["stop_hook_active"]
 return out
def parse(raw,key):
 if not isinstance(raw,bytes) or len(raw)>1_000_000:raise ValueError("oversized payload")
 return normalize(json.loads(raw),key)
def observe_cli():
 # A developer fixture CLI only, with an ephemeral key; no persistent output or hook registration.
 import os,sys
 try:
  result=parse(sys.stdin.buffer.read(1_000_001),os.urandom(32))
 except (ValueError,TypeError,UnicodeError):
  print("invalid fixture",file=sys.stderr);return 2
 print(json.dumps(result,sort_keys=True));return 0

"""Conservative Codex exec JSONL evidence classifier.
Catalog presence, candidate command reads, and actual skill activation are separate.
Never store prompts, command text, tool outputs, or transcript paths.
"""
import json,re
from pathlib import PurePath
SKILLS=frozenset("acceso_webs auditar-skills bibliotecario-memoria buscar-comparar-productos control-laboratorio crear-skills descubrir-skills ingenieria-fiable integrar-skills inventariar-skills organizaciondeltrabajo".split())
PATH=re.compile(r"(?<![\w.-])("+ "|".join(re.escape(s) for s in sorted(SKILLS))+r")/SKILL\.md(?=[\s'\";]|$)")
READ=re.compile(r"(?:^|[\s;])(?:cat|sed|head|tail|less)(?:\s|$)")
def summarize(lines):
 counts={}; candidate_reads=set(); errors=0; completed=False; failed=False; thread=False; limit=0
 for line in lines:
  if not isinstance(line,(str,bytes)):raise ValueError("bad trace line")
  limit+=len(line)
  if limit>8_000_000:raise ValueError("trace size limit")
  if not line.strip():continue
  try:e=json.loads(line)
  except (ValueError,UnicodeError):errors+=1;continue
  if not isinstance(e,dict):errors+=1;continue
  t=e.get("type")
  if t=="thread.started":thread=True
  elif t=="turn.completed":completed=True
  elif t in ("turn.failed","error"):failed=True
  elif t=="item.completed":
   i=e.get("item")
   if not isinstance(i,dict):errors+=1;continue
   k=i.get("type")
   # Unknown types are counted generically, never emitted verbatim.
   if k not in ("agent_message","reasoning","command_execution","file_change","mcp_tool_call","web_search","todo_list","collab_tool_call","error"):k="other"
   counts[k]=counts.get(k,0)+1
   if k=="command_execution" and i.get("exit_code")==0 and i.get("status")=="completed":
    cmd=i.get("command")
    if isinstance(cmd,str) and READ.search(cmd):
     candidate_reads.update(PATH.findall(cmd))
 return {"thread_started":thread,"turn_completed":completed,"turn_failed":failed,"parse_errors":errors,"completed_item_types":counts,"candidate_skill_reads":sorted(candidate_reads),"skill_activation_verified":False,"coverage":"complete_turn_events" if thread and completed and not failed and not errors else "incomplete","limitation":"A read-shaped command is not proof of complete skill load, version, selection, or ChatGPT L4."}

"""Conservative matching of observed tool outputs against pinned local skill files."""
import hashlib,re,pathlib
from difflib import SequenceMatcher
MATCH_READ=re.compile(r"(?:^|[\s;|])(?:cat|sed|head|tail|nl|awk|rg|grep|python3?)(?:\s|$)")
def match_manifest(command,output,manifests):
 if not isinstance(command,str) or not isinstance(output,str) or not MATCH_READ.search(command):return []
 if len(output)>500_000:return []
 out=output.strip()
 if not out:return []
 normcmd=command.replace("$HOME",str(pathlib.Path.home())).replace("~/",str(pathlib.Path.home())+"/")
 matches=[]
 for path,b in manifests.items():
  p=pathlib.Path(path);skill=p.parent.name
  # Match an explicit path, or a distinctive suffix ending in the skill manifest.
  mention=path in normcmd or f"/skills/{skill}/SKILL.md" in normcmd or f"skills/{skill}/SKILL.md" in normcmd
  text=b.decode().strip()
  full=text in out
  if not mention and not full:continue
  # A partial read is evidence only for a contiguous exact passage of >= 3
  # lines and >= 200 chars. Never upgrade it to a full manifest read.
  span=0;chars=0
  if mention and not full:
   left=text.splitlines();right=out.splitlines()
   m=SequenceMatcher(None,left,right,autojunk=False).find_longest_match()
   span=m.size;chars=len("\n".join(left[m.a:m.a+m.size]))
  if not mention and full:kind="full_content_path_unconfirmed"
  elif full:kind="full"
  elif span>=3 and chars>=200:kind="partial"
  else:kind="mention_only"
  matches.append({"skill":skill,"manifest_sha256":hashlib.sha256(b).hexdigest(),"output_sha256":hashlib.sha256(output.encode()).hexdigest(),"full_match":kind=="full","kind":kind,"matched_lines":len(text.splitlines()) if full else span,"matched_chars":len(text) if full else chars,"manifest_chars":len(text)})
 # Distinct caches with the same content are not independent evidence.
 return list({(x["skill"],x["manifest_sha256"],x["kind"]):x for x in matches}.values())

"""Classify native Codex item outputs without retaining raw content."""
import hashlib,json,re
from pathlib import Path
ALLOWED_TYPES={"commandExecution","functionCallOutput","dynamicToolCall","mcpToolCall","agentMessage","reasoning","userMessage","hookPrompt","plan","fileChange","webSearch","contextCompaction","subAgentActivity","collabAgentToolCall","imageView","sleep","imageGeneration","enteredReviewMode","exitedReviewMode"}
def text_parts(obj,depth=0):
 if depth>4:return
 if isinstance(obj,str):
  if len(obj)>500000:return
  yield obj
  if obj.lstrip().startswith(("{","[")):
   try:d=json.loads(obj)
   except ValueError:return
   yield from text_parts(d,depth+1)
 elif isinstance(obj,list):
  for v in obj[:100]:yield from text_parts(v,depth+1)
 elif isinstance(obj,dict):
  for k in ("text","contents","content","contentItems","output","result","aggregatedOutput","structuredContent"):
   if k in obj:yield from text_parts(obj[k],depth+1)
def classify(item,manifests):
 typ=item.get("type")
 if typ not in ("commandExecution","functionCallOutput","dynamicToolCall","mcpToolCall"):return []
 if typ=="commandExecution" and item.get("exitCode")!=0:return []
 if typ=="dynamicToolCall" and item.get("success") is not True:return []
 if typ=="mcpToolCall" and (item.get("error") or item.get("status")!="completed"):return []
 fields={"commandExecution":"aggregatedOutput","functionCallOutput":"output","dynamicToolCall":"contentItems","mcpToolCall":"result"}
 out=item.get(fields[typ])
 parts=list(text_parts(out))
 command=item.get("command","") if typ=="commandExecution" else ""
 args=item.get("arguments",{})
 pathinfo=command if isinstance(command,str) else ""
 if typ!="commandExecution" and isinstance(args,dict):
  pathinfo=" ".join(v for k,v in args.items() if k in ("path","file","skillPath","uri") and isinstance(v,str))
 rows=[]
 for path,b in manifests.items():
  if not isinstance(b,bytes):continue
  skill=Path(path).parent.name
  text=b.decode().strip()
  exact=[t for t in parts if text and text in t]
  if not exact:continue
  absolute_match=Path(path).is_absolute() and bool(re.search(r"(?<![\w./-])"+re.escape(path)+r"(?![\w./-])",pathinfo))
  explicit=path in pathinfo or f"/skills/{skill}/SKILL.md" in pathinfo
  rows.append({"skill":skill,"manifest_sha256":hashlib.sha256(b).hexdigest(),"type":typ,"output_sha256":hashlib.sha256(exact[0].encode()).hexdigest(),"full_content":True,"path_confirmed":explicit,"exact_path_confirmed":absolute_match,"path_evidence":"exact_catalog_path" if absolute_match else "compatible_suffix" if explicit else "unconfirmed"})
 strongest={}
 for r in rows:
  k=(r["skill"],r["manifest_sha256"],r["type"],r["path_confirmed"])
  if k not in strongest or r["exact_path_confirmed"]:strongest[k]=r
 return list(strongest.values())


def main():
 import argparse,sys
 p=argparse.ArgumentParser(description="Summarize Codex events without retaining tool contents.")
 p.add_argument("mode",choices=("hook_fixture","trace"))
 a=p.parse_args()
 if a.mode=="hook_fixture":return observe_cli()
 try:
  raw=sys.stdin.buffer.read(8_000_001)
  if len(raw)>8_000_000:raise ValueError("trace too large")
  print(json.dumps(summarize(raw.splitlines()),ensure_ascii=False));return 0
 except (ValueError,TypeError,UnicodeError):
  print("invalid trace",file=sys.stderr);return 2
if __name__=="__main__":raise SystemExit(main())
