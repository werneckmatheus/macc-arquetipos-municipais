"""Etapa 2 - arquétipos preliminares: padronização, PCA, K-means++ / Ward / GMM e índices de validação."""
from pathlib import Path
import pandas as pd, numpy as np, json
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.mixture import GaussianMixture
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score, adjusted_rand_score
R = Path(__file__).resolve().parents[2]; S = R/'03_modelagem/saidas'
b = pd.read_csv(R/'01_dados/processados/base_municipal_preliminar.csv')
VARS = ['log_populacao','log_densidade','pct_pop_urbana','log_pib_per_capita','pct_vab_agro',
        'pct_emp_industria_2010','pct_esgoto_rede','pct_agua_rede','pct_lixo_coletado']
d = b[b.populacao.notna()].copy()
uf = d.codigo_ibge.astype(str).str[:2]
for v in ['pct_emp_industria_2010']:            # 5 municípios criados após 2010: mediana da UF
    d['imputado_'+v] = d[v].isna()
    d[v] = d[v].fillna(d.groupby(uf)[v].transform('median'))
X = StandardScaler().fit_transform(d[VARS])
pca = PCA().fit(X); cum = pca.explained_variance_ratio_.cumsum(); nc = int(np.argmax(cum >= 0.85) + 1)
Z = PCA(n_components=nc).fit_transform(X)
rows=[]
for k in range(4,13):
    km = KMeans(k, init='k-means++', n_init=20, random_state=42).fit(Z)
    rows.append(dict(k=k, silhueta=silhouette_score(Z,km.labels_,sample_size=4000,random_state=1),
        calinski_harabasz=calinski_harabasz_score(Z,km.labels_), davies_bouldin=davies_bouldin_score(Z,km.labels_)))
val = pd.DataFrame(rows)
K = int(json.load(open(S/'k_escolhido.json'))['k']) if (S/'k_escolhido.json').exists() else None
if K is None:
    print(val.round(3).to_string()); raise SystemExit
km = KMeans(K, init='k-means++', n_init=50, random_state=42).fit(Z)
ward = AgglomerativeClustering(K, linkage='ward').fit(Z)
gmm = GaussianMixture(K, covariance_type='full', n_init=5, random_state=42).fit(Z)
d['cluster_kmeans'] = km.labels_; d['cluster_ward'] = ward.labels_; d['cluster_gmm'] = gmm.predict(Z)
concord = dict(ARI_kmeans_ward=adjusted_rand_score(km.labels_,ward.labels_), ARI_kmeans_gmm=adjusted_rand_score(km.labels_,d.cluster_gmm))
load = pd.DataFrame(PCA(n_components=nc).fit(X).components_.T, index=VARS, columns=[f'CP{i+1}' for i in range(nc)])
var = pd.DataFrame({'componente':[f'CP{i+1}' for i in range(len(VARS))],'variancia_explicada':pca.explained_variance_ratio_,'acumulada':cum})
for i in range(2): d[f'CP{i+1}'] = Z[:,i]
d.to_pickle(S/'_tmp_resultado.pkl'); load.to_pickle(S/'_tmp_cargas.pkl'); var.to_pickle(S/'_tmp_var.pkl'); val.to_pickle(S/'_tmp_val.pkl')
json.dump(dict(k=K, n_componentes=nc, variaveis=VARS, **concord), open(S/'_tmp_meta.json','w'))
prof = d.groupby('cluster_kmeans').agg(n=('codigo_ibge','size'), pop_total=('populacao','sum'), **{v:(v,'median') for v in ['populacao','densidade_hab_km2','pct_pop_urbana','pib_per_capita','pct_vab_agro','pct_emp_industria_2010','pct_esgoto_rede','pct_agua_rede','pct_lixo_coletado']})
print(val.round(3).to_string()); print(concord); print(nc, cum.round(3)); print(prof.round(1).to_string())
for c in range(K): print(c, ', '.join(d[d.cluster_kmeans==c].sort_values('populacao',ascending=False).nome.head(6)))
