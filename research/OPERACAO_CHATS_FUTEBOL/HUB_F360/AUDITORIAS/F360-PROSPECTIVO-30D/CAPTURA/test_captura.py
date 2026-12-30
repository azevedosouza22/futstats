"""Testes de arquivo em diretório descartável, sem chamadas externas nem jogos reais."""
import unittest, tempfile, csv, hashlib
from pathlib import Path
from unittest.mock import patch
import captura as c
from captura import p

class Teste(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d=self.d=Path(tmp.name)
        self.a=d/'agenda.csv'
        self.b=d/'b'
        self.b.write_bytes(b'base-de-teste')
        # O teste da camada de transporte isola a validação de base. A base real é testada à parte.
        contar=patch.object(p,'validate_base',return_value={'rows':1,'last_date':'2026-12-19'})
        contar.start()
        self.addCleanup(contar.stop)
        tabela=patch.object(p,'readcsv',return_value=[{'id_fonte':'abc'}])
        tabela.start()
        self.addCleanup(tabela.stop)
        self.f,self.m=d/'f',d/'m'
        self.f.write_bytes(b'\x00FONTE SINTETICA\r\n')
        linha=dict(id_partida='FICTICIO',liga='teste',temporada='teste',mandante='A',visitante='B')
        t=self.t=lambda hh:'2026-12-24T'+hh+':00-03:00'
        with self.a.open('w',newline='') as out:
            agenda=dict(linha,inicio_previsto_brt=t('12:00'),fonte_oficial='https://example.invalid/')
            w=csv.DictWriter(out,fieldnames=agenda)
            w.writeheader()
            w.writerow(agenda)
        self.x=dict(linha,inicio_previsto=t('12:00'),versao_snapshot='v01',criado_em=t('10:00'),
            fonte_capturada_em=t('09:59'),origem_previsao='teste',base_partidas=1,base_sha256=p.sha(self.b.read_bytes()),
            base_ultima_data='2026-12-19',commit_referencia='1'*40,recencia_bloqueada=True,aprovacao_operacional=False,celulas=[])
        for m in p.MARKETS:
            for j in p.PERIODS:
                r=dict.fromkeys(c.objeto(c.RAIZ/'ESQUEMA_SNAPSHOTS.json')['cell_required'])
                r.update(id_celula=m+j,id_sinal=m+j+'v01',mercado=m,periodo=j,status_selecao='ABSTER',status_documental='TESTE')
                self.x['celulas'].append(r)
        self.z=self.pasta()
        self.q=d/'read'
        self.r={'snapshot_id':'20261224/FICTICIO/v01','conferencia_integral_da_emissao':True}
        for i,nome in enumerate(('fonte.bin','matriz.json')):
            b=c.ler(self.z/nome)
            for ch in ('git','drive'):
                c.gravar(self.q/ch/nome,b)
            v=dict(sha256=p.sha(b),publicado_em=t('11:00'),lido=True)
            blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
            commit='1'*40
            self.r[nome]=dict(git=dict(v,blob=blob,commit=commit,na_ref=True,
                url='https://github.com/azevedosouza22/futstats/blob/'+commit+'/PREJOGO/'+self.r['snapshot_id']+'/'+nome),
                drive=dict(v,id=str(i),url='https://drive.google.com/file/d/'+str(i)+'/view',modificado_em=t('11:00')))

    def pasta(self,h='10:30'):
        self.m.write_bytes(p.canonical(self.x))
        return c.preparar(self.f,self.m,self.d,self.a,p.timestamp(self.t(h)))

    def verificar(self,hh=None):
        (self.q/'provedores.json').write_bytes(p.canonical(self.r))
        ev=None
        if hh:
            ev=self.d/'ev'
            ev.write_bytes(p.canonical(dict(snapshot_id=self.r['snapshot_id'],inicio_efetivo=self.t(hh),
                         fonte='https://example.invalid',verificado=True)))
        return c.conferir(self.z,self.q,self.b,self.a,ev)

    def test_estavel(self):
        self.assertEqual(self.z,self.pasta())
        self.assertEqual(self.verificar(),self.verificar())
        self.assertFalse(c.objeto(self.z/'recibo.json')['admissao_automatica'])
    def test_conflito(self):
        self.f.write_bytes(b'v2')
        self.assertRaises(ValueError,self.pasta)
        self.assertEqual(len(list((self.d/'ENTRADA').glob('*/fonte.bin'))),2)
    def test_revisao(self):
        self.x['versao_snapshot']='v02'
        self.assertEqual(c.objeto(self.pasta()/'controle.json')['anterior_sha256'],p.sha(c.ler(self.z/'matriz.json')))
    def test_atraso(self):
        self.assertRaises(ValueError,self.pasta,'12:00')
    def test_ausente(self):
        self.x['celulas'].pop()
        self.assertRaises(ValueError,self.pasta)
    def test_sem_matriz(self):
        self.m.write_bytes(b'{}')
        self.assertRaises(ValueError,c.preparar,self.f,self.m,self.d,self.a)
    def test_leitura(self):
        self.r['fonte.bin']['git']['na_ref']=False
        self.assertRaises(ValueError,self.verificar)
    def test_drive_tardio(self):
        self.r['fonte.bin']['drive'].update(publicado_em=self.t('12:01'),modificado_em=self.t('12:01'))
        self.assertRaises(ValueError,self.verificar)
    def test_divergencia(self):
        (self.q/'drive'/'fonte.bin').write_bytes(b'troca')
        self.assertRaises(ValueError,self.verificar)
    def test_duplicado(self):
        self.x['celulas'][0]=self.x['celulas'][1]
        self.assertRaises(ValueError,self.pasta)
    def test_sem_abster_inferido(self):
        self.x['celulas'][0]['lado']='Under'
        self.assertRaises(ValueError,self.pasta)
    def test_bloqueio(self):
        self.x['recencia_bloqueada']=False
        self.assertRaises(ValueError,self.pasta)
    def test_inicio_antecipado(self):
        self.verificar()
        self.assertEqual(self.verificar('10:59'),'SIMULAÇÃO TARDIA')
    def test_inicio_efetivo(self):
        self.verificar()
        self.assertEqual(self.verificar('12:03'),'REVISAR_ELEGIBILIDADE')
        self.assertEqual(c.ler(self.m),c.ler(self.z/'matriz.json'))
        self.assertFalse(c.objeto(next(self.z.glob('inicio_*.json')))['admissao_automatica'])

if __name__=='__main__':
    unittest.main()
