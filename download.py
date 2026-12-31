import urllib.request as web
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parent
records=json.loads((root/'reports.json').read_text('utf-8'))
def fetch(i):
    name,_,url,_,_=records[i]
    dest=directory/f'{i}.pdf'
    if not dest.exists():
        with web.urlopen(url,timeout=90) as page:
            data=page.read()
        if not data.startswith(b'%PDF') or b'%%EOF' not in data[-2048:]:
            raise ValueError(name+' 下载不完整')
        dest.write_bytes(data)
    print(name,dest.stat().st_size,flush=True)
if __name__=='__main__':
    directory=Path(sys.argv[1]) if len(sys.argv)>1 else root/'pdf'
    directory.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch,range(len(records))))
