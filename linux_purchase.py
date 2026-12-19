import random,json,re,os
from pathlib import Path
from web_agent_site.envs.web_agent_text_env import WebAgentTextEnv
random.seed(233)
env=WebAgentTextEnv(observation_mode="text",human_goals=True)
# Use goal zero, as in the smoke run. No reward inspection or alternate goal selection.
g=env.server.goals[0]
title=' '.join(re.findall(r'[a-zA-Z0-9]+',g['name'])[:12])
actions=['search['+title+']','click['+g['asin'].lower()+']']
opts=g['goal_options']
for v in (opts.values() if isinstance(opts,dict) else opts):
 actions.append('click['+v.lower()+']')
actions.append('click[buy now]')
os.umask(0o077)
Path('/tmp/control.json').write_text(json.dumps(dict(goal=0,actions=actions)))
print('known purchase prepared',len(actions))
