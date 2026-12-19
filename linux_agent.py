import json,urllib.request,urllib.parse,re,tempfile,subprocess,sys
from pathlib import Path
from hermit.common import RunOutput,load_callable
from hermit.agent.model.direct import Direct
from hermit.agent.model.llm import ChatClient
def run(task,adapter,*,params,base):
 q=task['instruction']
 model=Direct({},ChatClient.from_spec(params['model']))
 def ask(prompt):
  return model.run([{'role':'user','content':prompt}]).reply.strip()
 query=ask("Write only two short keyword terms for a search for the following request. No punctuation.\n"+q).splitlines()[0][:80]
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
 def search(text):
  url='https://en.wikipedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',list='search',srsearch=text,format='json',srlimit=3))
  req=urllib.request.Request(url,headers={'User-Agent':'HermitSmoke/1.0 (https://github.com/ruiling-smartbear/hermit)'})
  return json.load(urllib.request.urlopen(req,timeout=30))['query']['search']
 results=search(query) or search(query.split()[0])
 assert results, 'empty search'
 return RunOutput(output=ask("Answer the question briefly based on the web results.\n"+q+'\n'+str(results)[:1800]))
