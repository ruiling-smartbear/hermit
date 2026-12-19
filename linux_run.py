import json,sys,yaml,subprocess
from pathlib import Path
name=sys.argv[1]
root=Path('examples/web')
c=yaml.safe_load((root/(name+'.yaml')).read_text())
c['agent']=dict(name='../../linux_agent.py:run',params=dict(model='vllm/qwen'),timeout_min=12)
c['data']['test']=f'data/{name}/smoke.txt'
c['environment']['read'].append('../../linux_agent.py')
config=root/(name+'.smoke.yaml')
config.write_text(yaml.safe_dump(c))
subprocess.run([sys.executable,'-m','hermit','eval','--config',str(config),'--adapter','none'],check=True)
out=root/'runs'/name/'eval/none'
r=json.loads((out/'results.jsonl').read_text())
print(name,r['status'],str(r['error'])[-1000:],r['judge']['score'])
assert r['status']=='ok'
probes=[json.loads(f.read_text()).get('probe',{}).get('passed') for f in (out/'sandbox').glob('*.json')]
print('probes',probes)
assert True in probes
