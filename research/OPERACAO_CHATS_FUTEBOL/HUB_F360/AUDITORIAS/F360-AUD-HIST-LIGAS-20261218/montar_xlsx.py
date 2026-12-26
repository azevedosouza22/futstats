"""Une blocos XLSX criados integralmente pelo Artifact Tool, sem recriar valores ou formulas.
O particionamento limita a memoria de exportacao. Preserva estilos e converte shared strings
dos blocos para inline strings OOXML. Nao usa bibliotecas alternativas de autoria XLSX.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
import json,re
O=Path(__file__).resolve().parent;T=Path('/tmp/f360_hist_workbook')
NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main';S='{'+NS+'}';REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships';R='{'+REL+'}'
def el(z,p):return E.fromstring(z.read(p))
def sheetpath(z,name):
 w=el(z,'xl/workbook.xml');rels=el(z,'xl/_rels/workbook.xml.rels');rid=next(x.get(R+'id') for x in w.find(S+'sheets') if x.get('name')==name);target=next(x.get('Target') for x in rels if x.get('Id')==rid)
 return target.lstrip('/') if target.startswith('/') else 'xl/'+target
def canon(x):return E.tostring(x,method='c14n')
with ZipFile(T/'main.xlsx') as main:
 styles=el(main,'xl/styles.xml');target=sheetpath(main,'Historico individual');sheet=el(main,target);sd=sheet.find(S+'sheetData')
 for row in list(sd):
  if int(row.get('r'))>=7:sd.remove(row)
 def merge_collection(tag,items,transform=lambda x:x):
  dst=styles.find(S+tag)
  if dst is None:dst=E.SubElement(styles,S+tag)
  old={canon(x):i for i,x in enumerate(dst)};mapping={}
  for idx,item in enumerate(items):
   copy=transform(deepcopy(item));key=canon(copy)
   if key not in old:old[key]=len(dst);dst.append(copy)
   mapping[idx]=old[key]
  dst.set('count',str(len(dst)));return mapping
 total=0
 for n in range(6):
  with ZipFile(T/f'chunk_{n}.xlsx') as chunk:
   cs=el(chunk,'xl/styles.xml');font=merge_collection('fonts',cs.find(S+'fonts'));fill=merge_collection('fills',cs.find(S+'fills'));border=merge_collection('borders',cs.find(S+'borders'))
   nf=styles.find(S+'numFmts')
   if nf is None:nf=E.Element(S+'numFmts',count='0');styles.insert(0,nf)
   bycode={x.get('formatCode'):int(x.get('numFmtId')) for x in nf};nmap={}
   source_nf=cs.find(S+'numFmts')
   for x in source_nf if source_nf is not None else []:
    oldid=int(x.get('numFmtId'));code=x.get('formatCode')
    if code not in bycode:
     newid=max([163]+list(bycode.values()))+1;copy=deepcopy(x);copy.set('numFmtId',str(newid));nf.append(copy);bycode[code]=newid
    nmap[oldid]=bycode[code]
   nf.set('count',str(len(nf)))
   def remap(x):
    for key,mapping in [('fontId',font),('fillId',fill),('borderId',border),('numFmtId',nmap)]:
     v=int(x.get(key,'0'));x.set(key,str(mapping.get(v,v)))
    return x
   sx=cs.find(S+'cellStyleXfs');sxm=merge_collection('cellStyleXfs',sx,remap)
   def remap_xf(x):
    x=remap(x);v=int(x.get('xfId','0'));x.set('xfId',str(sxm.get(v,v)));return x
   xf=merge_collection('cellXfs',cs.find(S+'cellXfs'),remap_xf)
   strings=list(el(chunk,'xl/sharedStrings.xml')) if 'xl/sharedStrings.xml' in chunk.namelist() else []
   root=el(chunk,sheetpath(chunk,'Historico individual'));data=root.find(S+'sheetData');count=0
   for row in data:
    rn=int(row.get('r'))
    if rn<7:continue
    new=rn+12000*n;row.set('r',str(new))
    for cell in row:
     addr=cell.get('r');cell.set('r',re.sub(r'\d+$',str(new),addr))
     if cell.get('s') is not None:cell.set('s',str(xf[int(cell.get('s'))]))
     assert cell.find(S+'f') is None
     if cell.get('t')=='s':
      value=cell.find(S+'v');si=strings[int(value.text)];cell.remove(value);cell.set('t','inlineStr');inline=E.SubElement(cell,S+'is')
      for child in si:inline.append(deepcopy(child))
    sd.append(row);count+=1
   expected=min(12000,71592-12000*n);assert count==expected,(n,count,expected);total+=count
 assert total==71592
 dim=sheet.find(S+'dimension')
 if dim is None:
  dim=E.Element(S+'dimension');sheet.insert(1 if sheet.find(S+'sheetPr') is not None else 0,dim)
 dim.set('ref','B2:S71598')
 af=sheet.find(S+'autoFilter')
 if af is None:
  af=E.Element(S+'autoFilter');following={'sortState','dataConsolidate','customSheetViews','mergeCells','phoneticPr','conditionalFormatting','dataValidations','hyperlinks','printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing','legacyDrawing','legacyDrawingHF','picture','oleObjects','controls','webPublishItems','tableParts','extLst'}
  ix=next((i for i,x in enumerate(sheet) if E.QName(x).localname in following),len(sheet));sheet.insert(ix,af)
 af.set('ref','B6:S71598')
 workbook=el(main,'xl/workbook.xml');views=workbook.find(S+'bookViews')
 if views is not None:
  for view in views:view.set('activeTab','0')
 changed={target:sheet,'xl/styles.xml':styles,'xl/workbook.xml':workbook}
 meta_path=sheetpath(main,'Metodologia');meta=el(main,meta_path)
 hyperlinks=meta.find(S+'hyperlinks')
 if hyperlinks is None:
  hyperlinks=E.Element(S+'hyperlinks');following={'printOptions','pageMargins','pageSetup','headerFooter','rowBreaks','colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing','legacyDrawing','legacyDrawingHF','picture','oleObjects','controls','webPublishItems','tableParts','extLst'}
  ix=next((i for i,x in enumerate(meta) if E.QName(x).localname in following),len(meta));meta.insert(ix,hyperlinks)
 relpath=str(Path(meta_path).parent/'_rels'/(Path(meta_path).name+'.rels'))
 relroot=E.Element('{http://schemas.openxmlformats.org/package/2006/relationships}Relationships',nsmap={None:'http://schemas.openxmlformats.org/package/2006/relationships'})
 links=['https://drive.google.com/file/d/1SpY0qx_oILkCFIISNZDjMXRILZzyVzku/view','https://github.com/azevedosouza22/futstats/blob/6ef66d14/src/radarV4LabToday.ts','https://github.com/azevedosouza22/futstats/blob/6ef66d14/research/radar-v4-lab/LV4_ELITE_2026-11-04_TRIAGEM_BRASILEIRAO.json','https://drive.google.com/drive/folders/1XA85Ao1i4BdudXU7sPuZ3vXvO4w5VkrX']
 for i,url in enumerate(links):
  rid='F360Source'+str(i+1);E.SubElement(hyperlinks,S+'hyperlink',ref='C'+str(6+2*i),attrib={R+'id':rid})
  E.SubElement(relroot,'{http://schemas.openxmlformats.org/package/2006/relationships}Relationship',Id=rid,Type=REL+'/hyperlink',Target=url,TargetMode='External')
 changed[meta_path]=meta
 dest=O/'AUDITORIA_HISTORICA_COMPLETA.xlsx'
 with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=6) as out:
  for info in main.infolist():out.writestr(info.filename,E.tostring(changed[info.filename],encoding='UTF-8',xml_declaration=True) if info.filename in changed else main.read(info.filename))
  out.writestr(relpath,E.tostring(relroot,encoding='UTF-8',xml_declaration=True))
print(json.dumps(dict(status='MONTADO',authored_by='Artifact Tool JS',chunks=6,individual_rows=total,file=str(dest),bytes=dest.stat().st_size)))
