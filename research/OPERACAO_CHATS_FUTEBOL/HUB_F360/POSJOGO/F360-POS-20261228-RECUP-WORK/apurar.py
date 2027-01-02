"""F360 28/12. Apuração observacional. Só usa linhas já emitidas.
python apurar.py --base caminho/BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv --saida reproducao
Requer Python 3.10+, sem rede. Nunca escreve na base recebida.
"""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timedelta,timezone
from statistics import NormalDist,mean
from hashlib import sha256
from itertools import groupby
import csv,io,json,re,unicodedata,argparse
ROOT=Path(__file__).resolve().parent
def sha(p):return sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8-sig"))))
def js(p):return json.loads((ROOT/"input"/p).read_text())
def dump(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def csvout(p,rows,fields=None):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields or list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def norm(s):return ''.join(x for x in unicodedata.normalize("NFKD",s.casefold()) if x.isalnum())
def asbrt(s):return datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(timezone(timedelta(hours=-3))).isoformat(timespec="seconds")
def wilson(a,n):
    if not n:return [None,None]
    z=NormalDist().inv_cdf(.975);p=a/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*((p*(1-p)+z*z/(4*n))/n)**.5/d
    return [max(0,c-h),min(1,c+h)]
def rate(a,n):return a/n if n else None
def fmt(n):return 'N/D' if n is None else f'{100*n:.2f}%'.replace('.',',')
def disp(n):return str(n).replace('.',',')
def link(g,i=None):
    return g['url']+('' if i is None else 'summary/stats/'+['overall','1st-half','2nd-half'][i]+'/')+'?mid='+g['id']
keys=['gols','finalizacoes','chutes_no_alvo','escanteios'];M=['Gols','Finalizações','Chutes no gol','Escanteios'];P=['FT','1T','2T']
PT='Portugal';EG='Egito experimental';ALL='Conjunto descritivo';STD='LV4 convencional';EL='Elite';NA='N/D'
games=js('games.json');src=js('add.json');dest=js('dest.json')
def settlement(g,i):
    out=[];stats=[];eg=i>=3;idg=g['id'];at=g['emitted'];match=g['home']+' × '+g['away'];scope=EG if eg else PT
    start='2026-12-28T'+g['time']+':00-03:00'
    assert asbrt(at)<start and len(g['matrix'])==12
    mat_hash=sha256(' '.join(g['matrix']).encode()).hexdigest()
    for market,periods in enumerate(g['stats']):
        assert len(periods)==3 and all(len(x)==2 and all(type(v)==int and v>=0 for v in x) for x in periods)
        for t in (0,1):assert periods[0][t]==periods[1][t]+periods[2][t]
        for pi,pair in enumerate(periods):
            url=link(g,pi if market else None)
            for t,value in enumerate(pair):
                if market==2:assert value<=g['stats'][1][pi][t]
                stats.append(dict(id_flashscore=idg,id_liga=g['official'],competicao=g['league'],temporada=g['season'],rodada=g['round'],confronto=match,
                    previsto_brt=start,inicio_efetivo=NA,equipe=[g['home'],g['away']][t],posicao=['Mandante','Visitante'][t],mercado=M[market],periodo=P[pi],valor=value,
                    origem='Flashscore',aba='Summary, placar '+P[pi] if not market else 'Stats, '+['Match','1st Half','2nd Half'][pi],
                    campo=['Placar','Total shots','Shots on target','Corner kicks'][market],leitura='Direta',url=url,aba_consultada=g['url']+('' if not market else ('summary/stats/'+['overall','1st-half','2nd-half'][pi]+'/'))+('?mid='+idg if i in (2,3) else ''),
                    validacao='FT=1T+2T e alvo<=finalizações por equipe',registro_lote_utc=src['capture_utc']))
            j=market*3+pi;code=g['matrix'][j];m=re.fullmatch(r'(\*)?([OU])(\d+\.5)/(\d+)',code)
            assert m or code=='A'
            side=('Over' if m[2]=='O' else 'Under') if m else NA
            line=float(m[3]) if m else None;fq=int(m[4]) if m else None;method=(EL if m[1] else STD) if m else NA
            cell=('⭐ ' if method==EL else '')+m[2]+disp(line)+' · '+str(fq)+'%' if m else 'ABSTER'
            r=dict(id_celula='F360-28-'+idg+'-'+keys[market]+'-'+P[pi],id_flashscore=idg,grupo=scope,liga=g['league'],temporada=g['season'],confronto=match,
                previsto_brt=start,inicio_efetivo_brt=NA,emissao_extrato_utc=at,emissao_extrato_brt=asbrt(at),mercado=M[market],periodo=P[pi],alvo='Total das equipes',
                texto_extrato=cell,tipo='SINAL' if m else 'ABSTER',lado=side,linha=line if m else NA,frequencia_pct=fq if m else NA,metodo=method,
                origem='Chat LV4 elite, extrato pré-jogo de 28/12/2026',amostra_relatada='Web, 5 jogos por equipe' if eg else 'Base informada de 5.996 até 19/12, versão exata N/D',
                versao_original=NA,hash_original=NA,sha256_transcricao_12=mat_hash,original_nativo='Não disponível',registro_prejogo_id='N/D, sem publicação dupla prévia',
                under='Classe C, documental' if side=='Under' else 'Não aplicável',decisao_sdd='Sem liberação comprovada',coorte='Fora',aposta='Sem vínculo comprovado',recolhido_utc=src['capture_utc'])
            total=sum(pair);pend=i==2 and j in [4,5,7,8]
            result='ABSTER' if not m else 'VOID' if total==line else 'ACERTO' if ((total>line)==(side=='Over')) else 'ERRO'
            r.update(mandante_observado=pair[0],visitante_observado=pair[1],observado=total,resultado=result,fonte=url,
                preliminar_individual='PENDENTE' if pend else ('N/D, mapa por célula ausente' if m else 'ABSTER'),
                situacao='Resolvida' if pend else 'Revalidado' if m else 'Abstenção original',conferido_utc=src['capture_utc'])
            out.append(r)
    return out,stats
def summary(rows):
    n=Counter(r['resultado'] for r in rows);a=n['ACERTO'];e=n['ERRO'];k=a+e;ab=n['ABSTER'];s=len(rows)-ab
    lo,hi=wilson(a,k);by=defaultdict(list)
    for r in rows:
        if r['resultado'] in ('ACERTO','ERRO'):by[r['id_flashscore']].append(int(r['resultado']=='ACERTO'))
    leave=[(a-sum(v))/(k-len(v)) for v in by.values()] if len(by)>1 else []
    return dict(partidas=len({r['id_flashscore'] for r in rows}),jogos_avaliados=len(by),celulas=len(rows),sinais=s,acertos=a,erros=e,abster=ab,nd=s-k-n['VOID'],void=n['VOID'],taxa=rate(a,k),ic95_inf=lo,ic95_sup=hi,erro=rate(e,k),
        selecao=rate(s,len(rows)),apuracao=rate(k+n['VOID'],s),ic95_agrupado='N/D (<10 jogos)' if len(by)<10 else 'Requer revisão',media_por_jogo=mean(mean(v) for v in by.values()) if by else None,
        sem_um_min=min(leave) if leave else None,sem_um_max=max(leave) if leave else None)
def rank(rows):
    ranks=[];ds=[]
    for scope in [PT,EG,ALL]:
        g=[r for r in rows if scope==ALL or r['grupo']==scope]
        def add(d,s,rs):
            met=summary(rs)
            if d in ['Método','Lado','Frequência','Linha','Mercado, período e linha','Método e lado']:met['selecao']=None
            ranks.append(dict(grupo=scope,dimensao=d,segmento=s,**met))
        add('Total',scope,g)
        for dim,key in [('Liga','liga'),('Confronto','confronto'),('Mercado','mercado'),('Período','periodo'),('Método','metodo'),('Lado','lado'),('Frequência','frequencia_pct'),('Linha','linha')]:
            def label(r):
                if key=='linha':return r['lado']+' '+disp(r['linha']) if r['tipo']=='SINAL' else NA
                if key=='frequencia_pct':return str(r[key])+'%' if r['tipo']=='SINAL' else NA
                return r[key]
            values={'mercado':M,'periodo':P,'metodo':[STD,EL],'lado':['Over','Under'],'frequencia_pct':['70%','80%','90%','100%']}.get(key,list(dict.fromkeys(label(r) for r in g if label(r)!=NA)))
            for v in values:add(dim,v,[r for r in g if label(r)==v])
            if key in ('metodo','lado','frequencia_pct','linha'):add(dim,'Sem atribuição (ABSTER)',[r for r in g if r['tipo']=='ABSTER'])
        for m in M:
            for p in P:
                subset=[r for r in g if r['mercado']==m and r['periodo']==p];add('Mercado e período',m+' / '+p,subset)
                for v in dict.fromkeys((r['lado']+' '+disp(r['linha'])) if r['tipo']=='SINAL' else 'ABSTER' for r in subset):
                    add('Mercado, período e linha',m+' / '+p+' / '+v,[r for r in subset if (r['lado']+' '+disp(r['linha']) if r['tipo']=='SINAL' else 'ABSTER')==v])
        for met in (EL,STD):
            for side in ('Over','Under'):add('Método e lado',met+' / '+side,[r for r in g if r['metodo']==met and r['lado']==side])
        add('Método e lado','Sem atribuição (ABSTER)',[r for r in g if r['tipo']=='ABSTER'])
        for col,l,r in [('metodo',EL,STD),('lado','Over','Under')]:
            x,y=[summary([a for a in g if a[col]==k]) for k in (l,r)];ds.append(dict(grupo=scope,esquerda=l,direita=r,n1=x['sinais'],n2=y['sinais'],taxa1=x['taxa'],taxa2=y['taxa'],delta_pp=100*(x['taxa']-y['taxa'])))
        for _,vals in groupby([a for a in ranks if a['grupo']==scope],lambda a:a['dimensao']):
            vals=list(vals)
            if vals[0]['dimensao'] in ['Mercado e período','Mercado, período e linha']:continue
            assert sum(a['celulas'] for a in vals)==len(g)
    for pg in [PT,EG,ALL]:
        for dimension in ['Mercado e período','Mercado, período e linha']:
            assert sum(t['celulas'] for t in ranks if t['grupo']==pg and t['dimensao']==dimension)=={PT:36,EG:48,ALL:84}[pg]
    for stat in ['Total','Gols']:
        x,y=[summary([r for r in rows if r['grupo']==v and (stat=='Total' or r['mercado']==stat)]) for v in (PT,EG)]
        ds.append(dict(grupo=stat,esquerda=PT,direita=EG,n1=x['sinais'],n2=y['sinais'],taxa1=x['taxa'],taxa2=y['taxa'],delta_pp=100*(x['taxa']-y['taxa'])))
    def pos(r):return -(r['taxa'] if r['taxa']!=None else -1),-r['sinais'],r['segmento']
    order=list(dict.fromkeys(r['dimensao'] for r in ranks))
    ranks.sort(key=lambda x:([PT,EG,ALL].index(x['grupo']),order.index(x['dimensao']),pos(x)))
    return ranks,ds
def create_bases(base,out):
    prev=base.read_bytes();old=read(base);cols=list(old[0]);assert sha(base)=='1d7f31b33012756bdf5e1f0d49d7b19b25a7ed431bf203c4e7e9a36de6c926c2' and len(old)==6020 and prev.endswith(b'\n')
    assert len(cols)==55 and all(len(r)==55 and None not in r and r['id_fonte'] for r in old)
    incr=[];egy=[]
    for i,g in enumerate(games):
        rec=dict(id_fonte=g['id'],tipo_amostra='BASE_EXPERIMENTAL_F360_PESQUISA' if i<3 else 'EGITO_EXPERIMENTAL_SEGREGADO',equipe_amostra=NA,competicao=g['league']+' 2026/27',data='2026-12-28',data_titulo_fonte='2026-12-28',hora_exibida_fonte=g['time'],fuso_horario_fonte='America/Sao_Paulo',divergencia_data='nao',mandante=g['home'],visitante=g['away'])
        for pi,suffix in enumerate(['jogo','1t','2t']):
            for mi,k in enumerate(keys):
                pair=g['stats'][mi][pi]
                for s,v in zip(['mandante','visitante','total'],[*pair,sum(pair)]):rec[k+'_'+s+'_'+suffix]=v
        rec.update(fonte='Flashscore, leitura direta FT90/1T/2T',url_fonte=link(g,0),url_fonte_1t=link(g,1),url_fonte_2t=link(g,2),url_fonte_gols_por_tempo=link(g),sofascore_status='NAO_CONSULTADO',sofascore_url_partida=NA,observacoes='Rodada '+str(g['round'])+'. Horário previsto. Início efetivo N/D. 24 valores diretos. Fora da coorte e da produção.'+(' Egito isolado.' if i>=3 else ''))
        assert list(rec)==cols
        (incr if i<3 else egy).append(rec)
    def check(records):
        assert len({r['id_fonte'] for r in records})==len(records)
        assert len({tuple(norm(r[k]) for k in ('data','competicao','mandante','visitante')) for r in records})==len(records)
        for r in records:
            for k in keys:
                for side in ('mandante','visitante','total'):
                    a,b,c=[int(r[k+'_'+side+'_'+s]) for s in ('jogo','1t','2t')]
                    assert min(a,b,c)>=0 and a==b+c
                for s in ('jogo','1t','2t'):
                    assert int(r[k+'_total_'+s])==sum(int(r[k+'_'+p+'_'+s]) for p in ('mandante','visitante'))
                    for p in ('mandante','visitante'):
                        suffix='_'+p+'_'+s
                        assert int(r['chutes_no_alvo'+suffix])<=int(r['finalizacoes'+suffix])
    check(old+incr+egy);assert max(r['data'] for r in old)<'2026-12-28'
    xa=out/'BASE_INCREMENTAL_55COL.csv';xb=out/'BASE_EXPERIMENTAL_ATUALIZADA_55COL.csv';xc=out/'BASE_EXPERIMENTAL_EGITO.csv'
    assert base.resolve() not in {p.resolve() for p in [xa,xb,xc]}
    csvout(xa,incr,cols);csvout(xc,egy,cols);xb.write_bytes(prev+xa.read_bytes().split(b'\n',1)[1])
    assert xb.read_bytes().startswith(prev) and len(read(xb))==6023
    return dict(origem=sha(base),final=sha(xb),incremento=sha(xa),egito=sha(xc),prefixo_bytes=len(prev),originais=len(old),novos=len(incr),total=len(old+incr),egito_isolado=len(egy),ids_unicos=True,chaves_unicas=True,colunas=len(cols),quebras_herdadas=sum(r['data']<a['data'] for r,a in zip(old[1:],old)))
def build(out,base=None):
    out.mkdir(exist_ok=True,parents=True)
    rows=[];stats=[];prior=[];recons=[];sol=[]
    checks=['*O8.5/90','*U17.5/100','*U5.5/100','*O2.5/90'];assert [games[2]['matrix'][j] for j in [4,5,7,8]]==checks
    for i,g in enumerate(games):
        mat,obs=settlement(g,i);rows+=mat;stats+=obs
        a,e,u=g['prev'];before=[r for r in mat if r['situacao']=='Revalidado'];s=summary(before)
        prior.append(dict(confronto=mat[0]['confronto'],pre_acertos=a,pre_erros=e,pre_pendentes=u,revalidados_acertos=s['acertos'],revalidados_erros=s['erros'],delta_acertos=s['acertos']-a,delta_erros=s['erros']-e,**summary(mat)))
        for r in mat:
            if r['tipo']=='ABSTER':continue
            arg={k:r[k] for k in ['id_celula','confronto','mercado','periodo','texto_extrato','metodo','lado','linha','frequencia_pct','preliminar_individual','mandante_observado','visitante_observado','observado','resultado','fonte']}
            if r['situacao']=='Resolvida':
                sol.append(dict(**arg,matriz_confere='Sim, extrato 14:43:06 UTC',resolucao='Liquidada documentalmente',justificativa=f"{r['observado']} {'>' if r['observado']>r['linha'] else '<'} {disp(r['linha'])}"))
            else:
                # Só relações implicadas por grupos unânimes. Jamais copiar o desfecho novo para uma célula pretérita.
                unan='Jogo sem erros' if not e else 'Chutes no gol com 100% no preliminar' if r['mercado']=='Chutes no gol' else NA
                recons.append(dict(**arg,preliminar_jogo_acertos=a,preliminar_jogo_erros=e,preliminar_jogo_pendentes=u,resultado_implicado_pelo_grupo='ACERTO' if unan!=NA else NA,base_da_implicacao=unan,
                    concordancia_individual_direta=NA,delta_A_jogo=s['acertos']-a,delta_E_jogo=s['erros']-e,motivo='Mapa antigo individual não localizado. Apuração independente. Confronto conciliado.' if (a,e)==(s['acertos'],s['erros']) else 'Divergência agregada. Revisar origem.',referencia_utc='2026-12-29T17:15:53Z'))
    signals=[r for r in rows if r['tipo']=='SINAL'];assert len(rows)==len({r['id_celula'] for r in rows})==84
    assert len(stats)==len({(r['id_flashscore'],r['posicao'],r['periodo'],r['mercado']) for r in stats})==168
    assert len(signals)==43 and len(recons)==39 and len(sol)==4
    assert all(r['resultado_implicado_pelo_grupo']==NA or r['resultado_implicado_pelo_grupo']==r['resultado'] for r in recons)
    matrix=[{k:v for k,v in r.items() if k not in ('mandante_observado','visitante_observado','observado','resultado','fonte','preliminar_individual','situacao','conferido_utc')} for r in rows]
    names=['MATRIZES_ORIGINAIS_RECUPERADAS.csv','AUDITORIA_INDIVIDUAL_43_SINAIS.csv','ESTATISTICAS_FLASHScore_28DEZ.csv','RECONCILIACAO_39_SINAIS_PRELIMINARES.csv','RESOLUCAO_4_PENDENCIAS.csv']
    for name,rs in zip(names,[matrix,signals,stats,recons,sol]):csvout(out/name,rs)
    ranks,delta=rank(rows)
    csvout(out/'RANKING_COMPLETO_IC95.csv',ranks);csvout(out/'COMPARACOES_PP.csv',delta);csvout(out/'CONCILIACAO_POR_JOGO.csv',prior)
    info=dict(escopo='DOCUMENTAL_CONDICIONADO',coorte_inclusoes=0,estatisticas=len(stats),celulas=len(rows),pendentes_estatisticos=0,
        por_confronto=prior,por_grupo={t:summary([r for r in rows if t==ALL or r['grupo']==t]) for t in [PT,EG,ALL]},preliminar_revalidado=summary([r for r in rows if r['situacao']=='Revalidado']),solucoes=summary([r for r in rows if r['situacao']=='Resolvida']),comparacoes=delta,
        anteriores_unanimes=sum(r['resultado_implicado_pelo_grupo']!=NA for r in recons),anteriores_com_rotulo_nativo=0,fonte=src['capture_utc'])
    if base:info['base']=create_bases(base,out)
    dump(out/'RESULTADOS.json',info)
    return rows,stats,ranks,info
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--saida',type=Path,default=Path('reproducao'));p.add_argument('--base',type=Path)
    a=p.parse_args();*_,info=build(a.saida,a.base);print(json.dumps(info['por_grupo'],ensure_ascii=False,indent=2))
