"""v2 - arquétipos: padronização, PCA (>= 85%), K-means++ (Ward e GMM de comparação), índices para k = 4..12
e teste de estabilidade por bootstrap (ARI médio). Mesmo método do v1 (03_modelagem/scripts/02_arquetipos.py),
com emissões per capita por setor (SEEG), frota por habitante (SENATRAN), nível REGIC e VAB industrial 2021.

k é lido de k_escolhido_v2.json (se não existir, o script só imprime os índices e para).
Saídas em saidas/: validacao_k_v2.csv, pca_cargas_v2.csv, pca_variancia_v2.csv, _tmp_arquetipos_v2.pkl, _tmp_meta_v2.json
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score

V2 = Path(__file__).resolve().parent
S = V2 / 'saidas'
b = pd.read_csv(V2 / 'base_municipal_v2.csv', encoding='utf-8-sig')

V1 = ['log_populacao', 'log_densidade', 'pct_pop_urbana', 'log_pib_per_capita', 'pct_vab_agro',
      'pct_vab_industria',                       # substitui pct_emp_industria_2010 (Atlas 2010) do v1
      'pct_esgoto_rede', 'pct_agua_rede', 'pct_lixo_coletado']
EMIS = ['emis_pc_transportes', 'emis_pc_energia_exc_transportes', 'emis_pc_residuos_tratado', 'emis_pc_agro', 'emis_pc_mut']
FROTA = ['auto_por_mil_hab', 'moto_por_mil_hab', 'onibus_por_mil_hab', 'caminhao_por_mil_hab']
d = b.copy()
# caudas longas: emissões per capita em log1p (t/hab); frota por mil hab winsorizada em P1-P99 (emplacamento de frotas e locadoras)
for v in EMIS:
    d['t_' + v] = np.log1p(d[v].clip(lower=0))
for v in FROTA:
    lo, hi = d[v].quantile([.01, .99])
    d['t_' + v] = d[v].clip(lo, hi)
VARS = V1 + ['t_' + v for v in EMIS] + ['t_' + v for v in FROTA] + ['regic_classe']
assert d[VARS].notna().all().all()
X = StandardScaler().fit_transform(d[VARS])
pca = PCA().fit(X)
cum = pca.explained_variance_ratio_.cumsum()
nc = int(np.argmax(cum >= 0.85) + 1)
Z = PCA(n_components=nc).fit_transform(X)

N_BOOT = 100
def estabilidade(k, ref, rng):
    """Bootstrap: reamostra com reposição, reajusta o K-means, classifica TODOS os municípios pelo centróide mais próximo
    e mede o ARI contra a partição de referência."""
    aris = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(Z), len(Z))
        km = KMeans(k, init='k-means++', n_init=5, random_state=int(rng.integers(1e9))).fit(Z[idx])
        aris.append(adjusted_rand_score(ref, km.predict(Z)))
    return float(np.mean(aris)), float(np.percentile(aris, 5)), float(np.min(aris))

rows = []
rng = np.random.default_rng(20261201)
part = {}
for k in range(4, 13):
    km = KMeans(k, init='k-means++', n_init=20, random_state=42).fit(Z)
    wd = AgglomerativeClustering(k, linkage='ward').fit(Z)
    gm = GaussianMixture(k, covariance_type='full', n_init=3, random_state=42).fit(Z)
    part[k] = km.labels_
    m, p5, mn = estabilidade(k, km.labels_, rng)
    tam = np.bincount(km.labels_)
    rows.append(dict(k=k, silhueta=silhouette_score(Z, km.labels_), calinski_harabasz=calinski_harabasz_score(Z, km.labels_),
                     davies_bouldin=davies_bouldin_score(Z, km.labels_), ari_bootstrap_medio=m, ari_bootstrap_p05=p5, ari_bootstrap_min=mn,
                     ari_kmeans_ward=adjusted_rand_score(km.labels_, wd.labels_), ari_kmeans_gmm=adjusted_rand_score(km.labels_, gm.predict(Z)),
                     silhueta_ward=silhouette_score(Z, wd.labels_), menor_grupo=int(tam.min()), maior_grupo=int(tam.max()),
                     pop_maior_grupo_mi=float(pd.Series(d.populacao.values).groupby(km.labels_).sum().max() / 1e6)))
val = pd.DataFrame(rows)
val['n_bootstrap'] = N_BOOT
val.to_csv(S / 'validacao_k_v2.csv', index=False, encoding='utf-8-sig')
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print('variáveis:', len(VARS), '| componentes:', nc, '| variância acumulada:', cum.round(3))
print(val.round(3).to_string(index=False))

load = pd.DataFrame(PCA(n_components=nc).fit(X).components_.T, index=VARS, columns=[f'CP{i+1}' for i in range(nc)])
load.round(4).reset_index().rename(columns={'index': 'variavel'}).to_csv(S / 'pca_cargas_v2.csv', index=False, encoding='utf-8-sig')
pd.DataFrame({'componente': [f'CP{i+1}' for i in range(len(VARS))], 'variancia_explicada': pca.explained_variance_ratio_, 'acumulada': cum}).to_csv(S / 'pca_variancia_v2.csv', index=False, encoding='utf-8-sig')

kf = V2 / 'k_escolhido_v2.json'
if not kf.exists():
    raise SystemExit('k_escolhido_v2.json ainda não existe: escolha k e rode de novo.')
K = int(json.load(open(kf, encoding='utf-8'))['k'])
km = KMeans(K, init='k-means++', n_init=50, random_state=42).fit(Z)
wd = AgglomerativeClustering(K, linkage='ward').fit(Z)
gm = GaussianMixture(K, covariance_type='full', n_init=5, random_state=42).fit(Z)
d['cluster_kmeans'] = km.labels_; d['cluster_ward'] = wd.labels_; d['cluster_gmm'] = gm.predict(Z)
for i in range(2): d[f'CP{i+1}'] = Z[:, i]
m, p5, mn = estabilidade(K, km.labels_, np.random.default_rng(7))
meta = dict(k=K, n_componentes=nc, variancia_acumulada=float(cum[nc - 1]), variaveis=VARS, n_municipios=len(d),
            silhueta=float(silhouette_score(Z, km.labels_)), ARI_kmeans_ward=float(adjusted_rand_score(km.labels_, wd.labels_)),
            ARI_kmeans_gmm=float(adjusted_rand_score(km.labels_, d.cluster_gmm)), ari_bootstrap_medio=m, ari_bootstrap_p05=p5, n_bootstrap=N_BOOT,
            var_cp1=float(pca.explained_variance_ratio_[0]), var_cp2=float(pca.explained_variance_ratio_[1]))
json.dump(meta, open(S / '_tmp_meta_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
d.to_pickle(S / '_tmp_arquetipos_v2.pkl')
med = ['populacao', 'densidade_hab_km2', 'pct_pop_urbana', 'pib_per_capita', 'pct_vab_agro', 'pct_vab_industria', 'pct_esgoto_rede', 'pct_lixo_coletado',
       'emis_pc_transportes', 'emis_pc_energia_exc_transportes', 'emis_pc_residuos_tratado', 'emis_pc_agro', 'emis_pc_mut',
       'auto_por_mil_hab', 'moto_por_mil_hab', 'onibus_por_mil_hab', 'caminhao_por_mil_hab', 'regic_classe']
prof = d.groupby('cluster_kmeans').agg(n=('codigo_ibge', 'size'), pop_mi=('populacao', lambda s: s.sum() / 1e6), **{v: (v, 'median') for v in med})
print({k: round(v, 3) if isinstance(v, float) else v for k, v in meta.items() if k != 'variaveis'})
print(prof.round(2).T.to_string())
for c in range(K):
    s = d[d.cluster_kmeans == c]
    print(c, '|', ', '.join(s.sort_values('populacao', ascending=False).nome.head(7)), '|', (s.regiao.value_counts(normalize=True) * 100).round(0).to_dict(),
          '| REGIC', s.regic_classe.value_counts().sort_index(ascending=False).to_dict())
