"""Ensaios isolados de falha e integridade. Nada é enviado aos provedores."""
import datetime as dt
import unittest
import alertas as a
import emissor as e
import test_captura as anterior

class Alertas(unittest.TestCase):
    def setUp(self):
        self.h = dt.datetime(2026,12,31,10,10,tzinfo=a.BRT)
        self.linha = dict(id_partida='EXEMPLO',mandante='A',visitante='B',inicio_previsto_brt=self.h.isoformat())
        self.s={'estados':{}}
        self.obs={'consulta_completa':True,'evidencia_consulta':'unidade','jogos':{}}

    def chamar(self, minutos=0):
        r=a.avaliar([self.linha],self.s,self.obs,self.h-dt.timedelta(minutes=minutos))
        self.s=r['estado']
        return [ev['estado'] for ev in r['eventos']]

    def test_prazos(self):
        self.assertEqual(self.chamar(121),[])
        self.assertEqual(self.chamar(120),[a.AUSENTE])
        self.assertEqual(self.chamar(1),[])
        self.assertEqual(self.chamar(0),[a.VENCIDO])
        self.assertEqual(self.chamar(-1),[])

    def test_antecipacao(self):
        self.obs['jogos']['EXEMPLO']={'inicio_atual':(self.h-dt.timedelta(minutes=20)).isoformat()}
        self.assertEqual(self.chamar(20),[a.VENCIDO])

    def test_sem_adiar(self):
        self.obs['jogos']['EXEMPLO']={'inicio_atual':(self.h+dt.timedelta(minutes=20)).isoformat()}
        self.assertEqual(self.chamar(0),[a.VENCIDO])

    def test_fila_sem_dupla(self):
        self.obs['jogos']['EXEMPLO']={'estado':'FILA'}
        self.assertEqual(self.chamar(60),['FILA_SEM_DUPLA'])
        self.assertEqual(self.chamar(50),[])

    def test_erro_e_recuperacao(self):
        r=self.obs['jogos']['EXEMPLO']={'estado':'FALHA_HASH','versao':'v01','evidencia':'teste','acao':'conferir'}
        self.assertEqual(self.chamar(200),['FALHA_HASH'])
        self.assertEqual(self.chamar(190),[])
        r.update(estado=a.DUPLA,recibo_conferido=True,ultima_publicacao=(self.h-dt.timedelta(minutes=175)).isoformat(),resolvidas=['FALHA_HASH'])
        self.assertEqual(self.chamar(170),[a.DUPLA,'NORMALIZADO'])
        self.assertEqual(self.chamar(-10),[])

    def test_falha_consulta(self):
        self.obs.update(consulta_completa=False,infra=[dict(canal='FILA',estado='FALHA_FILA',evidencia='teste',acao='reler')])
        self.assertEqual(self.chamar(20),['FALHA_FILA'])
        self.assertEqual(self.chamar(15),[])

    def test_duplicidade(self):
        self.assertRaises(ValueError,a.avaliar,[self.linha]*2,self.s,self.obs,self.h)

    def test_sem_recibo(self):
        self.obs['jogos']['EXEMPLO']={'estado':a.DUPLA,'versao':'v01'}
        self.assertRaises(ValueError,self.chamar,30)

    def test_tardia(self):
        self.obs['jogos']['EXEMPLO']={'estado':a.DUPLA,'versao':'v01','recibo_conferido':True,
                                     'evidencia':'teste','ultima_publicacao':self.h.isoformat()}
        self.assertRaises(ValueError,self.chamar,-1)

    def test_revisao(self):
        self.obs['jogos']['EXEMPLO']={'estado':'FALHA_VERSAO','versao':'v01','acao':'reler'}
        self.assertEqual(self.chamar(220),['FALHA_VERSAO'])
        self.obs['jogos']['EXEMPLO']['versao']='v02'
        self.assertEqual(self.chamar(210),['FALHA_VERSAO'])

class Emissao(unittest.TestCase):
    def setUp(self):
        self.t=anterior.Teste()
        self.addCleanup(self.t.doCleanups)
        self.t.setUp()
        self.x=self.t.x
        e.p.validate_base.return_value.update(sha256=self.x['base_sha256'], columns=55)
        e.p.readcsv.return_value[0]['data']='2026-12-19'
        self.x.update(fonte_sha256=e.p.sha(self.t.f.read_bytes()),tipo_fonte='EXPORTACAO_INTEGRAL_NA_ORIGEM',
                      emissao_integral_conferida=True,motivo_nd='Dados sintéticos de unidade')
        self.x['celulas'][0].update(status_selecao='SINAL',lado='Under',linha=8.5,metodo='ELITE',
                                    origem_classe='DOCUMENTAL_NAO_REPRODUZIVEL',frequencia_historica=0.8)
        for nome in ('fonte.bin','matriz.json'):
            self.t.r[nome]['git']['branch']='research/f360-hub-chats-2026-11-21'
            self.t.r[nome]['drive']['pasta_verificada']=True
        self.t.r['matriz.json']['git']['commit']=self.t.r['fonte.bin']['git']['commit']
        self.checar()

    def checar(self):
        return e.checar(self.x,self.t.f.read_bytes(),self.t.b,self.t.a,e.p.timestamp(self.t.t('10:10')))

    def test_sem_recuperacao_posterior(self):
        self.x['tipo_fonte']='EXTRATO'
        self.assertRaises(ValueError,self.checar)

    def test_sem_preencher(self):
        self.x['celulas'][-1]['status_selecao']='PENDENTE DOCUMENTAL'
        self.assertRaises(ValueError,self.checar)

    def test_hash(self):
        self.x['fonte_sha256']='0'*64
        self.assertRaises(ValueError,self.checar)

    def test_nao_trocar_base(self):
        self.x['base_sha256']='9'*64
        self.assertRaises(ValueError,self.checar)

    def test_sem_falsa_reproducao(self):
        self.x['celulas'][0]['origem_classe']='MOTOR_REPRODUZIVEL_COMPROVADO'
        self.assertRaises(ValueError,self.checar)

    def test_mantem_normalizacao_original(self):
        original=e.p.normalize_league
        with e.grafia_documental(self.t.b) as usou:
            self.assertFalse(usou)
            self.assertIs(e.p.normalize_league,original)
        self.assertIs(e.p.normalize_league,original)

if __name__=='__main__':
    unittest.main()
