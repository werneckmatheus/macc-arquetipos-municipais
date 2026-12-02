"""Demonstração do MCDA para o Rio de Janeiro (3304557), 22 medidas da escala base.

Tudo aqui é DEMONSTRAÇÃO do encadeamento: notas C3-C6, perfis de peso, limiares de preferência e
distribuições do Monte Carlo são provisórios/ilustrativos. Não usar como resultado.
Saídas em 05_mcda/saidas/.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import pandas as pd

import mcda

AQUI = Path(__file__).resolve().parent
SAI = AQUI / "saidas"
SAI.mkdir(exist_ok=True)
SEMENTE = 20261201
N_MC = 10000
CRIT = ["C1", "C2", "C3", "C4", "C5", "C6"]
SENTIDOS = ["min", "max", "max", "max", "max", "max"]
ROTULO = "demonstração — insumos provisórios/ilustrativos"


def salvar(df, nome):
    df.to_csv(SAI / nome, index=False, encoding="utf-8-sig")


md = pd.read_csv(AQUI / "matriz_desempenho.csv", encoding="utf-8-sig")
pf = pd.read_csv(AQUI / "perfis_pesos.csv", encoding="utf-8-sig")
X = md[CRIT].to_numpy(float)
m = len(md)
perfis = {r.perfil: np.array([getattr(r, c) for c in CRIT]) for r in pf.itertuples()}

# ---- funções de preferência (PROVISÓRIAS: a calibrar com o painel) ----
# C1 e C2: linear com p = amplitude P10-P90 da carteira e q = 5% de p (os extremos, como o backup de
# data centers com MAC de R$ 63.659/t, não esticam a escala). C3-C6: em V com p = 4 (amplitude da escala 1-5).
def limiares(col):
    p = float(np.percentile(col, 90) - np.percentile(col, 10))
    return {"tipo": "linear", "q": 0.05 * p, "p": p}

FUNCOES = [limiares(X[:, 0]), limiares(X[:, 1])] + [{"tipo": "v", "p": 4.0}] * 4
salvar(pd.DataFrame([{"criterio": c, "sentido": s, "tipo": f["tipo"], "q": f.get("q", 0.0), "p": f["p"],
                      "status": "provisório"} for c, s, f in zip(CRIT, SENTIDOS, FUNCOES)]),
       "funcoes_preferencia_demo.csv")

# ---- 1) ranking por MAC x PROMETHEE II (e TOPSIS) por perfil ----
pos_mac = mcda.posicoes(X[:, 0], maior_melhor=False)
rk = md[["id", "medida", "C1", "C2"]].rename(columns={"C1": "mac_r_por_t", "C2": "abatimento_t_ano"})
rk["pos_MAC"] = pos_mac
taus = []
for nome, w in perfis.items():
    r = mcda.promethee2(X, w, SENTIDOS, FUNCOES)
    t = mcda.topsis(X, w, SENTIDOS)
    u = mcda.promethee2(X, w, SENTIDOS, None)            # sensibilidade: função usual em todos os critérios
    rk[f"fluxo_liquido | {nome}"] = r["fluxo_liquido"].round(4)
    rk[f"pos_PROMETHEE | {nome}"] = r["posicao"]
    rk[f"pos_TOPSIS | {nome}"] = t["posicao"]
    taus.append({"perfil": nome,
                 "tau_MAC_x_PROMETHEE": mcda.kendall_tau(pos_mac, r["posicao"]),
                 "tau_MAC_x_PROMETHEE_funcao_usual": mcda.kendall_tau(pos_mac, u["posicao"]),
                 "tau_MAC_x_TOPSIS": mcda.kendall_tau(pos_mac, t["posicao"]),
                 "tau_PROMETHEE_x_TOPSIS": mcda.kendall_tau(r["posicao"], t["posicao"]),
                 "medidas_que_mudam_5_ou_mais_posicoes": int((np.abs(pos_mac - r["posicao"]) >= 5).sum()),
                 "top5_MAC_que_ficam_no_top5": int(((pos_mac <= 5) & (r["posicao"] <= 5)).sum()),
                 "status": ROTULO})
rk["status"] = ROTULO
taus = pd.DataFrame(taus)
salvar(rk.sort_values("pos_MAC"), "ranking_mac_vs_promethee.csv")
salvar(taus, "kendall_tau.csv")

# fluxos completos, pesos iguais
r_ig = mcda.promethee2(X, perfis["Pesos iguais"], SENTIDOS, FUNCOES)
salvar(pd.DataFrame({"id": md.id, "medida": md.medida, "fluxo_positivo": r_ig["fluxo_positivo"],
                     "fluxo_negativo": r_ig["fluxo_negativo"], "fluxo_liquido": r_ig["fluxo_liquido"],
                     "posicao": r_ig["posicao"], "status": ROTULO}).sort_values("posicao"),
       "promethee_fluxos_pesos_iguais.csv")

# ---- 2) Monte Carlo da MACC ----
med = md[["id", "medida", "setor"]].assign(mac=md.C1, abatimento=md.C2)
mc = mcda.monte_carlo_macc(med, n=N_MC, seed=SEMENTE)
q = lambda a, p: np.percentile(a, p, axis=0)
resumo_mc = pd.DataFrame({
    "id": md.id, "medida": md.medida, "mac_base": md.C1,
    "mac_p05": q(mc["mac"], 5), "mac_p50": q(mc["mac"], 50), "mac_p95": q(mc["mac"], 95),
    "prob_mac_negativo": (mc["mac"] < 0).mean(axis=0),
    "abat_base": md.C2, "abat_p05": q(mc["abatimento"], 5), "abat_p50": q(mc["abatimento"], 50),
    "abat_p95": q(mc["abatimento"], 95),
    "custo_capital_anual_assumido": mc["decomposicao"]["custo_capital_anual"],
    "economia_energia_anual_assumida": mc["decomposicao"]["economia_energia_anual"],
    "status": "provisório (distribuições e decomposição de custo assumidas)"})
salvar(resumo_mc.round(4), "monte_carlo_macc_resumo.csv")
# estabilidade da ordenação por MAC sob o Monte Carlo
pos_mc = np.argsort(np.argsort(mc["mac"], axis=1), axis=1) + 1
tau_mc = np.array([mcda.kendall_tau(pos_mac, pos_mc[i]) for i in range(0, N_MC, 10)])

# ---- 3) SMAA ----
ORD = X[:, 2:]
P_ORD = 0.25   # PROVISÓRIO: cada nota ordinal sobe ou desce um nível com probabilidade 0,25 para cada lado


def fabrica_amostrador():
    estado = {"i": 0}
    def gera(rng):
        i = estado["i"] % N_MC
        estado["i"] += 1
        u = rng.random(ORD.shape)
        passo = np.where(u < P_ORD, -1, np.where(u > 1 - P_ORD, 1, 0))
        ordinais = np.clip(ORD + passo, 1, 5)
        return np.column_stack([mc["mac"][i], mc["abatimento"][i], ordinais])
    return gera


metodo = lambda M, w: mcda.promethee2(M, w, SENTIDOS, FUNCOES)["fluxo_liquido"]
sm = mcda.smaa(fabrica_amostrador(), mcda.amostrador_pesos_simplex(6), metodo, n=N_MC, seed=SEMENTE + 1)
acc = sm["aceitabilidade"]
assert np.allclose(acc.sum(0), 1) and np.allclose(acc.sum(1), 1)
df_acc = pd.DataFrame(acc, columns=[f"b_pos{r}" for r in range(1, m + 1)])
df_acc.insert(0, "medida", md.medida); df_acc.insert(0, "id", md.id)
df_acc["posicao_media"] = sm["posicao_media"]
df_acc["aceit_top5"] = acc[:, :5].sum(axis=1)
df_acc["status"] = ROTULO
salvar(df_acc.round(5), "smaa_aceitabilidade_pesos_uniformes.csv")
df_pc = pd.DataFrame(sm["pesos_centrais"], columns=[f"peso_central_{c}" for c in CRIT])
df_pc.insert(0, "b_pos1", acc[:, 0]); df_pc.insert(0, "medida", md.medida); df_pc.insert(0, "id", md.id)
df_pc["status"] = ROTULO
salvar(df_pc.round(4), "smaa_pesos_centrais.csv")

# SMAA por perfil (pesos Dirichlet em torno do perfil, concentração 50)
linhas = []
sm_perfil = {}
for k, (nome, w) in enumerate(perfis.items()):
    s = mcda.smaa(fabrica_amostrador(), mcda.amostrador_pesos_perfil(w, 50.0), metodo, n=5000, seed=SEMENTE + 10 + k)
    sm_perfil[nome] = s
    for i in range(m):
        linhas.append({"perfil": nome, "id": md.id[i], "medida": md.medida[i], "b_pos1": s["aceitabilidade"][i, 0],
                       "aceit_top3": s["aceitabilidade"][i, :3].sum(), "aceit_top5": s["aceitabilidade"][i, :5].sum(),
                       "posicao_media": s["posicao_media"][i], "n": 5000, "concentracao_dirichlet": 50,
                       "status": ROTULO})
salvar(pd.DataFrame(linhas).round(5), "smaa_por_perfil.csv")

# ---- 4) rateio do custo das medidas multipropósito (análise de sensibilidade) ----
# Sem o CAPEX das fichas nesta versão, o rateio incide sobre o custo líquido anualizado total da medida
# (hipótese: nas três medidas, de MAC positivo, o custo é essencialmente CAPEX anualizado): MAC_f = f x MAC.
MULTI = [21, 9, 20]
linhas = []
taus_rateio = []
for f in (1.0, 0.5, 0.25):
    Xf = X.copy()
    sel = md.id.isin(MULTI).to_numpy()
    Xf[sel, 0] = X[sel, 0] * f
    pm = mcda.posicoes(Xf[:, 0], maior_melhor=False)
    res = {nome: mcda.promethee2(Xf, w, SENTIDOS, FUNCOES) for nome, w in perfis.items()}   # limiares fixos (caso base)
    for i in np.where(sel)[0]:
        linha = {"fracao_custo_atribuida_ao_carbono": f, "id": md.id[i], "medida": md.medida[i],
                 "mac_r_por_t": Xf[i, 0], "pos_MAC": pm[i]}
        for nome in perfis:
            linha[f"pos_PROMETHEE | {nome}"] = res[nome]["posicao"][i]
            linha[f"fluxo_liquido | {nome}"] = round(res[nome]["fluxo_liquido"][i], 4)
        linha["status"] = "análise de sensibilidade — rateio hipotético, não é resultado"
        linhas.append(linha)
    taus_rateio.append({"fracao_custo_atribuida_ao_carbono": f,
                        **{f"tau_MAC_x_PROMETHEE | {nome}": mcda.kendall_tau(pm, res[nome]["posicao"]) for nome in perfis},
                        "status": "análise de sensibilidade — rateio hipotético, não é resultado"})
rateio = pd.DataFrame(linhas)
salvar(rateio, "sensibilidade_rateio_capex.csv")
taus_rateio = pd.DataFrame(taus_rateio)
salvar(taus_rateio, "sensibilidade_rateio_capex_tau.csv")

# ---- figuras ----
TINTA, TINTA2, GRADE = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": TINTA, "axes.labelcolor": TINTA2,
                     "xtick.color": TINTA2, "ytick.color": TINTA2, "axes.edgecolor": "#c2c2c2"})
curto = lambda s: s if len(s) <= 46 else s[:44] + "…"
rot = [f"{i} · {curto(n)}" for i, n in zip(md.id, md.medida)]

# Figura 1: posição por MAC x posição no PROMETHEE II por perfil
ordem = np.argsort(pos_mac)
fig, ax = plt.subplots(figsize=(10.5, 8.2))
y = np.arange(m)
series = [("MAC (só custo-efetividade)", pos_mac, "#191919", "D")] + [
    (f"PROMETHEE II · {nome}", rk[f"pos_PROMETHEE | {nome}"].to_numpy(), cor, "o")
    for nome, cor in zip(perfis, ["#257de0", "#f47230", "#00b894", "#f2a600"])]
todas = np.column_stack([s[1] for s in series])[ordem]
ax.hlines(y, todas.min(axis=1), todas.max(axis=1), color="#c2c2c2", lw=1.2, zorder=1)
desloc = [0.0, -0.27, -0.09, 0.09, 0.27]      # desloca cada série na vertical para posições coincidentes não se cobrirem
for (nome, pos, cor, marc), dy in zip(series, desloc):
    ax.scatter(pos[ordem], y + dy, s=62 if marc == "D" else 40, color=cor, marker=marc, edgecolor="white", linewidth=1.2,
               zorder=3, label=nome)
ax.set_yticks(y); ax.set_yticklabels([rot[i] for i in ordem], color=TINTA)
ax.invert_yaxis(); ax.set_xlim(0.3, m + 0.7); ax.set_xticks([1, 5, 10, 15, 20, 22])
ax.set_xlabel("Posição na ordenação (1 = melhor)")
ax.grid(axis="x", color=GRADE, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.tick_params(length=0)
fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.02, 0.0), ncol=3, frameon=False, fontsize=8.5)
fig.suptitle("Rio de Janeiro: ordenação por MAC e por PROMETHEE II, por perfil de pesos", x=0.02, ha="left",
             fontsize=12, fontweight="bold")
fig.text(0.02, 0.935, "Medidas ordenadas pelo MAC. Demonstração: notas C3–C6 provisórias e perfis ilustrativos, não elicitados.",
         fontsize=9, color=TINTA2)
fig.tight_layout(rect=(0, 0.06, 1, 0.93))
fig.savefig(SAI / "fig1_ranking_mac_vs_promethee.png", dpi=170, facecolor="white"); plt.close(fig)

# Figura 2: aceitabilidade SMAA por posição (pesos uniformes no simplex)
ordem2 = np.argsort(sm["posicao_media"])
cmap = LinearSegmentedColormap.from_list("azul", ["#ffffff", "#cce3fd", "#6aabf1", "#257de0", "#0e3d7e"])
fig, ax = plt.subplots(figsize=(11.5, 8.2))
A = acc[ordem2] * 100
im = ax.imshow(A, cmap=cmap, vmin=0, vmax=max(50, A.max()), aspect="auto")
ax.set_xticks(np.arange(m)); ax.set_xticklabels(np.arange(1, m + 1))
ax.set_yticks(np.arange(m)); ax.set_yticklabels([rot[i] for i in ordem2], color=TINTA)
ax.set_xticks(np.arange(-.5, m), minor=True); ax.set_yticks(np.arange(-.5, m), minor=True)
ax.grid(which="minor", color="white", lw=2); ax.tick_params(which="both", length=0)
for s in ax.spines.values(): s.set_visible(False)
for i in range(m):
    for j in range(m):
        if A[i, j] >= 10:
            ax.text(j, i, f"{A[i, j]:.0f}", ha="center", va="center", fontsize=7.5,
                    color="white" if A[i, j] >= 30 else TINTA)
ax.set_xlabel("Posição r (1 = melhor)")
cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02); cb.set_label("Aceitabilidade b(i, r), % das iterações")
cb.outline.set_visible(False)
fig.suptitle("Rio de Janeiro: aceitabilidade por posição na SMAA (PROMETHEE II, pesos uniformes no simplex)",
             x=0.02, ha="left", fontsize=12, fontweight="bold")
fig.text(0.02, 0.935, f"{N_MC:,} iterações".replace(",", ".") + "; C1 e C2 do Monte Carlo provisório; C3–C6 provisórias (±1 nível). "
         "Células com 10% ou mais trazem o valor.", fontsize=9, color=TINTA2)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(SAI / "fig2_smaa_aceitabilidade.png", dpi=170, facecolor="white"); plt.close(fig)

# ---- resumo no terminal ----
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 48)
print("== Posições =="); print(rk.sort_values("pos_MAC")[["id", "medida", "mac_r_por_t", "pos_MAC"] + [c for c in rk if c.startswith("pos_PROM")]].to_string(index=False))
print("\n== Tau de Kendall =="); print(taus.drop(columns="status").round(3).to_string(index=False))
print(f"\nTau entre a ordem por MAC base e a ordem por MAC em cada sorteio do MC: mediana {np.median(tau_mc):.3f}, mínimo {tau_mc.min():.3f}")
print("\n== Monte Carlo =="); print(resumo_mc[["id", "mac_base", "mac_p05", "mac_p50", "mac_p95", "prob_mac_negativo", "abat_p05", "abat_p95"]].round(2).to_string(index=False))
print("\n== SMAA (pesos uniformes) =="); print(df_acc.sort_values("posicao_media")[["id", "medida", "b_pos1", "aceit_top5", "posicao_media"]].round(3).to_string(index=False))
print("\n== Pesos centrais (b1 > 1%) =="); print(df_pc[df_pc.b_pos1 > 0.01].drop(columns="status").round(3).to_string(index=False))
t = pd.read_csv(SAI / "smaa_por_perfil.csv", encoding="utf-8-sig")
print("\n== SMAA por perfil: três maiores b1 =="); print(t.sort_values(["perfil", "b_pos1"], ascending=[True, False]).groupby("perfil").head(3)[["perfil", "id", "medida", "b_pos1", "aceit_top5"]].round(3).to_string(index=False))
print("\n== Rateio =="); print(rateio[[c for c in rateio if not c.startswith("fluxo") and c != "status"]].round(3).to_string(index=False))
print(taus_rateio.drop(columns="status").round(3).to_string(index=False))
