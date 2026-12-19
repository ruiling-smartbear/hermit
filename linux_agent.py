import json,urllib.request,urllib.parse,re,tempfile,subprocess,sys
from pathlib import Path
from hermit.common import RunOutput,load_callable
from hermit.agent.model.direct import Direct
from hermit.agent.model.llm import ChatClient
def run(task,adapter,*,params,base):
 q=task['instruction']
 model=None
 def ask(prompt):
  return model.run([{'role':'user','content':prompt}]).reply.strip()
 query=" ".join(re.findall(r"[a-zA-Z]{5,}",q)[:2]) or "shirt"
 if 'session' in task:
  with tempfile.TemporaryDirectory() as folder:
   work=Path(folder)
   mount,=load_callable('client/hooks.py:prepare',base)(task,work)
   (work/'store').symlink_to(mount['source'])
   def act(action):
    return json.loads(subprocess.check_output([sys.executable,'shop.py',action],cwd=work))
   for words in [query,'shirt','blue','shoes']:
    page=act('search['+words+']')
    products=[i for i in page['actions']['clickables'] if re.fullmatch('[a-z0-9]{10}',i)]
    if products:break
   assert products,'no search hits'
   page=act('click['+products[0]+']')
   assert act('click[buy now]')['done']
   return RunOutput(output='Purchase complete')
