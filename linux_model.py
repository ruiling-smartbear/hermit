import json,torch
from http.server import HTTPServer,BaseHTTPRequestHandler
from transformers import AutoModelForCausalLM, AutoTokenizer
name='Qwen/Qwen3-4B-Instruct-2507'
torch.set_num_threads(3)
tok=AutoTokenizer.from_pretrained(name)
model=AutoModelForCausalLM.from_pretrained(name,torch_dtype=torch.bfloat16).eval()
class Server(BaseHTTPRequestHandler):
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  x=tok.apply_chat_template(data['messages'],add_generation_prompt=True,return_tensors='pt')
  with torch.inference_mode():
   y=model.generate(x,do_sample=False,max_new_tokens=96)[0,x.shape[1]:]
  reply=tok.decode(y,skip_special_tokens=True).strip()
  body=json.dumps(dict(choices=[dict(message=dict(role='assistant',content=reply),finish_reason="stop")],usage=dict(prompt_tokens=x.shape[1],completion_tokens=len(y)))).encode()
  self.send_response(200); self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(body)
print('ready',flush=True)
HTTPServer(('127.0.0.1',8000),Server).serve_forever()
