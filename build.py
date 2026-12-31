"""生成全文段落、原表网格和数字核对记录。运行前先执行 download.py。"""
from download import records,root,Path,json,sys
import pypdfium2 as pdf, pdfplumber, re
directory=Path(sys.argv[1]) if len(sys.argv)>1 else root/'pdf'
chunks=[]; grids=[]; audit=[]
for i,(name,title,url,at,rows) in enumerate(records):
    path=directory/f'{i}.pdf'
    doc=pdf.PdfDocument(path)
    section='封面及目录'
    texts=[]
    for j in range(len(doc)):
        page=doc[j]
        tp=page.get_textpage()
        s=re.sub(r'[\r\n]+','\n',tp.get_text_range()).strip()
        tp.close();page.close()
        texts.append(s)
        for line in s.splitlines():
            compact=re.sub(r'\s+','',line)
            if re.fullmatch(r'第[一二三四五六七八九十百]+节[一-龥、与及（）]{2,30}',compact):
                section=compact
        for k in range(0,len(s),520):
            chunks.append(dict(name=name,page=j+1,chapter=section,id=f'C{i+1:02}-P{j+1}-{k//520+1}',text=name+' '+s[k:k+580]))
    print(name,len(doc),flush=True)
    doc.close()
    with pdfplumber.open(path,pages=[at,at+1]) as tablepdf:
        for page in tablepdf.pages:
            for t,grid in enumerate(page.extract_tables()):
                grids.append(dict(name=name,page=page.page_number,table=t+1,rows=grid))
    normalize=lambda s:re.sub(r'[\s,，]','',s).replace('−','-')
    for m,r in enumerate(rows):
        checks=[normalize(f'{num:.2f}') for num in r]
        found=[n+1 for n in range(at-1,min(at+1,len(texts))) if all(v in normalize(texts[n]) for v in checks)]
        if not found: print('REVIEW',name,m,[(v,v in normalize(''.join(texts[at-1:at+1]))) for v in checks])
        audit.append(dict(id=f'C{i+1:02}-{m+1}',name=name,values=r,pages=found))
for key,content in [('fulltext',chunks),('tables',grids),('audit',audit)]:
    (root/(key+'.json')).write_text(json.dumps(content,ensure_ascii=False,separators=(',',':')),'utf-8')
print('段落',len(chunks),'表格',len(grids),'四项数值在同页',sum(bool(a['pages']) for a in audit))
