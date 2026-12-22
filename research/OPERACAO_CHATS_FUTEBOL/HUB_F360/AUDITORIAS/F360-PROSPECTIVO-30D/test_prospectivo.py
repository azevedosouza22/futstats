import unittest,tempfile,copy,json,csv
from pathlib import Path
import prospectivo as f
class Controls(unittest.TestCase):
 def setUp(self):
  self.plan={'publicacao_protocolo_em':'2026-12-22T16:00:00Z','coorte_inicio':'2026-12-23','coorte_fim':'2027-01-21'}
  self.p={'id_partida':'SYNTHETIC-NOT-COHORT','liga':'TEST','temporada':'2026/27','mandante':'A','visitante':'B','inicio_previsto':'2026-12-23T10:00:00-03:00','fonte_emitida_em':None,'fonte_capturada_em':'2026-12-22T17:59:00Z','criado_em':'2026-12-22T18:00:00Z','origem_previsao':'TEST','versao_snapshot':'v1','base_partidas':6013,'base_sha256':'synthetic','base_ultima_data':'2026-12-20','commit_referencia':'synthetic','recencia_bloqueada':True,'aprovacao_operacional':False,'celulas':[{'id_sinal':str(i),'mercado':m,'periodo':p,'status_selecao':'ABSTER'} for i,(m,p) in enumerate((m,p) for m in f.MARKETS for p in f.PERIODS)]}
  for c in self.p['celulas']:
   c.update({k:None for k in ('id_celula','lado','linha','metodo','frequencia_historica','media_historica','historicos_ids','janela_historica_original','origem_classe','versao_metodologica','commit_modelo','defasagem_dias','status_documental')})
   c['id_celula']=c['id_sinal']
  self.r={k:'synthetic' for k in ('git_commit','git_blob_sha','git_url','drive_id','drive_url','raw_source_sha256','raw_source_url')};self.r.update(git_readback_verified=True,drive_readback_verified=True,git_published_at='2026-12-22T18:01:00Z',drive_created_at='2026-12-22T18:02:00Z')
 def valid(self):self.r['sha256_payload_canonico']=f.sha(f.canonical(self.p));return f.validate_snapshot(self.p,self.r,self.plan)
 def test_prospective_document_not_operational(self):self.assertFalse(self.valid()['operational_approved'])
 def test_late_publication_boundary(self):
  self.r['git_published_at']=self.p['inicio_previsto']
  with self.assertRaises(ValueError):self.valid()
 def test_hash_changed(self):
  self.r['sha256_payload_canonico']='wrong'
  with self.assertRaises(ValueError):f.validate_snapshot(self.p,self.r,self.plan)
 def test_duplicate_cell(self):
  self.p['celulas'][1]=self.p['celulas'][0].copy()
  with self.assertRaises(ValueError):self.valid()
 def test_no_publication_readback(self):
  self.r['git_readback_verified']=False
  with self.assertRaises(ValueError):self.valid()
 def test_no_zero_for_missing_and_void(self):
  self.assertEqual(f.grade('Under',2,None),'PENDENTE ESTATÍSTICO');self.assertEqual(f.grade('Under',2,2),'VOID');self.assertEqual(f.grade('Under',.5,0),'ACERTO');self.assertEqual(f.grade('Over',.5,0),'ERRO')
 def test_no_rate_for_no_evaluations(self):self.assertIsNone(f.stats([])['taxa_acerto']);self.assertEqual(f.wilson(0,0),(None,None))
 def test_protected_lock(self):
  self.p['recencia_bloqueada']=False
  with self.assertRaises(ValueError):self.valid()
 def test_bh_frozen_family(self):self.assertEqual(f.bh([.01,.04,1,1,1]),[.05,.1,1,1,1])
 def stats(self):return [{'mercado':m,'periodo':p,'equipe':t,'valor':2 if p=='FT90' else 1,'origem':'DIRETO','tempo_regulamentar':True,'fonte_url':'synthetic','consulta_em':'2026-12-24T01:00:00Z'} for m in f.MARKETS for p in f.PERIODS for t in ('mandante','visitante')]
 def test_24_periods_and_sot(self):
  x=self.stats();self.assertEqual(len(f.validate_statistics(x)),24);x[0]['valor']=3
  with self.assertRaises(ValueError):f.validate_statistics(x)
 def test_negative_and_missing_counts(self):
  for val in (-1,None,'',False):
   with self.assertRaises(ValueError):f.integer(val)
 def test_irreproducible_cannot_claim_engine(self):
  c=self.p['celulas'][0];c.update(status_selecao='SINAL',lado='Under',metodo='ELITE',linha=1.5,origem_classe='MOTOR_REPRODUZIVEL_COMPROVADO')
  with self.assertRaises(ValueError):self.valid()
 def test_early_protocol_requirement(self):
  self.plan['publicacao_protocolo_em']='2026-12-23T00:00:00-03:00'
  with self.assertRaises(ValueError):self.valid()
 def test_rank_excludes_void_denominator(self):
  rows=[{'resultado':x,'id_partida':'synthetic','lado':'Under'} for x in ['ACERTO','ERRO','VOID','ABSTER']];r=f.stats(rows);self.assertEqual((r['taxa_acerto'],r['sinais_avaliados'],r['VOID']),(0.5,2,1))
 def test_origin_arms_insufficient_are_nd(self):
  p={'contrastes':[{'id':str(i),'variavel':'lado','grupo0':['Under'],'grupo1':['Over']} for i in range(5)],'bootstrap_final':10000,'semente_bootstrap':20261223};r=f.contrasts([],p);self.assertTrue(all(x['q_BH'] is None and x['diferenca'] is None for x in r))
 def test_double_count_rejected(self):
  r={'id_partida':'SYNTHETIC','mercado':'Gols','periodo':'1T','lado':'Over','metodo':'ELITE','resultado':'ACERTO'}
  with self.assertRaises(ValueError):f.ensure_canonical([r,r.copy()])
 def test_unknown_agenda_not_zero_matches(self):self.assertIsNone(f.coverage([],[],False)['cobertura_selecao'])
 def test_base_append_preserves_original_bytes_and_dedup(self):
  path=Path(__file__).parent/'base/BASE_REFERENCIA_6013_55COL.csv';rows=f.readcsv(path);r=rows[0].copy();r.update(id_fonte='SYNTHETIC-NEW',mandante='SYNTHETIC-A',visitante='SYNTHETIC-B');old=path.read_bytes()
  with tempfile.TemporaryDirectory() as t:
   inc=Path(t)/'increment.csv';f.writecsv(inc,[rows[0],r],list(rows[0]));o=Path(t)/'out.csv';rec=f.append_base(path,inc,o);self.assertEqual(rec['incorporadas'],1);self.assertEqual(rec['after']['rows'],6014);self.assertTrue(o.read_bytes().startswith(old));self.assertEqual(path.read_bytes(),old)
 def test_actual_start_required_for_final_prospective_flag(self):
  self.assertFalse(self.valid()['prospectivo_verificado']);self.p['inicio_efetivo']=self.p['inicio_previsto'];self.assertTrue(self.valid()['prospectivo_verificado'])
 def test_actual_earlier_than_publication(self):
  self.p['inicio_efetivo']='2026-12-22T18:01:30Z'
  with self.assertRaises(ValueError):self.valid()
if __name__=='__main__':unittest.main(verbosity=2)
