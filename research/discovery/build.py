"""Rebuild the browser index with Python and numpy. No publication data required."""
import hashlib, json, pathlib, urllib.request, struct
import numpy as np
root = pathlib.Path(__file__).parent
def fetch(name, sha):
    url = 'https://huggingface.co/minishlab/potion-base-8M/resolve/bf8b056651a2c21b8d2565580b8569da283cab23/'+name
    with urllib.request.urlopen(url, timeout=90) as r:
        data = r.read()
    if hashlib.sha256(data).hexdigest()!=sha:
        raise ValueError('Unexpected model version')
    return data
data=fetch('model.safetensors','f65d0f325faadc1e121c319e2faa41170d3fa07d8c89abd48ca5358d9a223de2')
vocab=json.loads(fetch('tokenizer.json','e67e803f624fb4d67dea1c730d06e1067e1b14d830e2c2202569e3ef0f70bb50'))['model']['vocab']
offset=8+struct.unpack('<Q',data[:8])[0]
w=np.frombuffer(data,dtype='<f4',offset=offset).reshape(len(vocab),256)
scale=np.maximum(np.max(np.abs(w),axis=1),1e-9)/127
tokens=sorted(vocab,key=vocab.get)
(root/'tokens.json').write_text(json.dumps(tokens,ensure_ascii=False,separators=(',',':')))
(root/'vectors.bin').write_bytes(scale.astype('<f4').tobytes()+np.rint(w/scale[:,None]).astype('i1').tobytes())
