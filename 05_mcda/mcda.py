"""Módulo MCDA do estudo (Etapa 4 — acoplamento MACC-MCDA).

Depende apenas de numpy e pandas. Funções principais:

- ahp_pesos(matriz_pareada)              -> pesos (autovetor principal), lambda_max, IC, RC
- promethee2(matriz, pesos, sentidos, funcoes_preferencia) -> fluxos positivo, negativo e líquido
- topsis(matriz, pesos, sentidos)        -> coeficiente de proximidade
- smaa(amostrador_de_matriz, amostrador_de_pesos, metodo, n) -> aceitabilidade por posição e pesos centrais
- monte_carlo_macc(medidas, n, seed)     -> distribuições de MAC e de abatimento por medida
- kendall_tau(x, y)                      -> tau-b de Kendall entre duas ordenações

Convenção: matriz de desempenho com alternativas nas linhas e critérios nas colunas.
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
import pandas as pd

# Índices aleatórios de Saaty (IR) para matrizes de ordem 1 a 15.
INDICE_ALEATORIO_SAATY = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41,
    9: 1.45, 10: 1.49, 11: 1.51, 12: 1.48, 13: 1.56, 14: 1.57, 15: 1.59,
}


# ----------------------------------------------------------------------------
# AHP
# ----------------------------------------------------------------------------
def ahp_pesos(matriz_pareada) -> dict:
    """Pesos do AHP pelo autovetor principal da matriz de comparações pareadas.

    Devolve dict com: pesos (soma 1), lambda_max, IC = (lambda_max - n)/(n - 1)
    e RC = IC / IR (IR de Saaty). Para n <= 2 a matriz é sempre consistente (RC = 0).
    """
    A = np.asarray(matriz_pareada, dtype=float)
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("A matriz pareada precisa ser quadrada.")
    n = A.shape[0]
    if np.any(A <= 0):
        raise ValueError("A matriz pareada precisa ter todos os elementos positivos.")
    if not np.allclose(A * A.T, 1.0, rtol=1e-6, atol=1e-6):
        raise ValueError("A matriz pareada precisa ser recíproca (a_ji = 1/a_ij).")
    if n not in INDICE_ALEATORIO_SAATY:
        raise ValueError("Ordem da matriz fora da tabela de índices aleatórios (1 a 15).")
    autovalores, autovetores = np.linalg.eig(A)
    k = int(np.argmax(autovalores.real))
    lambda_max = float(autovalores[k].real)
    w = np.abs(autovetores[:, k].real)
    w = w / w.sum()
    ic = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ic = 0.0 if abs(ic) < 1e-12 else float(ic)
    ir = INDICE_ALEATORIO_SAATY[n]
    rc = ic / ir if ir > 0 else 0.0
    return {"pesos": w, "lambda_max": lambda_max, "IC": ic, "RC": float(rc)}


# ----------------------------------------------------------------------------
# Utilidades comuns
# ----------------------------------------------------------------------------
def _sinais(sentidos: Sequence, k: int) -> np.ndarray:
    """Converte sentidos ('max'/'min' ou +1/-1) em vetor de sinais (+1 maximizar, -1 minimizar)."""
    if len(sentidos) != k:
        raise ValueError("O número de sentidos difere do número de critérios.")
    s = []
    for v in sentidos:
        if isinstance(v, str):
            t = v.strip().lower()
            if t.startswith("max"):
                s.append(1.0)
            elif t.startswith("min"):
                s.append(-1.0)
            else:
                raise ValueError(f"Sentido desconhecido: {v!r} (use 'max' ou 'min').")
        else:
            if v not in (1, -1):
                raise ValueError("Sentido numérico deve ser +1 (maximizar) ou -1 (minimizar).")
            s.append(float(v))
    return np.array(s)


def _pesos_norm(pesos, k: int) -> np.ndarray:
    w = np.asarray(pesos, dtype=float)
    if w.shape != (k,):
        raise ValueError("O número de pesos difere do número de critérios.")
    if np.any(w < 0) or w.sum() <= 0:
        raise ValueError("Pesos devem ser não negativos e ter soma positiva.")
    return w / w.sum()


def posicoes(pontuacao, maior_melhor: bool = True) -> np.ndarray:
    """Posição ordinal (1 = melhor) a partir de uma pontuação. Empates: ordem de entrada."""
    x = np.asarray(pontuacao, dtype=float)
    ordem = np.argsort(-x if maior_melhor else x, kind="stable")
    pos = np.empty(len(x), dtype=int)
    pos[ordem] = np.arange(1, len(x) + 1)
    return pos


# ----------------------------------------------------------------------------
# PROMETHEE II
# ----------------------------------------------------------------------------
def _preferencia(d: np.ndarray, func) -> np.ndarray:
    """Aplica a função de preferência P(d) à diferença d (já orientada: d > 0 favorece a)."""
    if func is None or isinstance(func, str):
        tipo, q, p = (func or "usual"), 0.0, None
    else:
        tipo, q, p = func.get("tipo", "usual"), func.get("q", 0.0), func.get("p")
    tipo = str(tipo).strip().lower()
    if tipo == "usual":          # tipo I: qualquer diferença positiva é preferência estrita
        return (d > 0).astype(float)
    if tipo in ("v", "em_v", "em v", "v-shape"):   # tipo III: cresce linearmente até p
        if p is None or p <= 0:
            raise ValueError("Função em V exige limiar de preferência p > 0.")
        return np.clip(d / p, 0.0, 1.0)
    if tipo == "linear":         # tipo V: indiferença até q, linear entre q e p, estrita acima de p
        if p is None or q is None or not (p > q >= 0):
            raise ValueError("Função linear exige limiares p > q >= 0.")
        return np.clip((d - q) / (p - q), 0.0, 1.0)
    raise ValueError(f"Função de preferência desconhecida: {tipo!r}.")


def promethee2(matriz, pesos, sentidos, funcoes_preferencia=None) -> dict:
    """PROMETHEE II.

    matriz: (m alternativas x k critérios); pesos: k valores (normalizados internamente);
    sentidos: 'max'/'min' (ou +1/-1) por critério;
    funcoes_preferencia: lista com um item por critério — 'usual', {'tipo': 'linear', 'q': .., 'p': ..}
    ou {'tipo': 'v', 'p': ..}. Limiares na unidade do próprio critério. None = usual em todos.

    Devolve dict com fluxo_positivo, fluxo_negativo, fluxo_liquido (divididos por m - 1),
    a matriz de preferência agregada pi (m x m) e a posição (1 = melhor).
    """
    X = np.asarray(matriz, dtype=float)
    if X.ndim != 2:
        raise ValueError("A matriz de desempenho precisa ter duas dimensões.")
    m, k = X.shape
    if m < 2:
        raise ValueError("São necessárias ao menos duas alternativas.")
    w = _pesos_norm(pesos, k)
    s = _sinais(sentidos, k)
    if funcoes_preferencia is None:
        funcoes_preferencia = ["usual"] * k
    if len(funcoes_preferencia) != k:
        raise ValueError("O número de funções de preferência difere do número de critérios.")
    pi = np.zeros((m, m))
    for j in range(k):
        col = X[:, j] * s[j]
        d = col[:, None] - col[None, :]          # d[a, b] > 0: a é melhor que b no critério j
        pi += w[j] * _preferencia(d, funcoes_preferencia[j])
    np.fill_diagonal(pi, 0.0)
    fi_pos = pi.sum(axis=1) / (m - 1)
    fi_neg = pi.sum(axis=0) / (m - 1)
    fi = fi_pos - fi_neg
    return {"fluxo_positivo": fi_pos, "fluxo_negativo": fi_neg, "fluxo_liquido": fi,
            "pi": pi, "posicao": posicoes(fi)}


# ----------------------------------------------------------------------------
# TOPSIS
# ----------------------------------------------------------------------------
def topsis(matriz, pesos, sentidos) -> dict:
    """TOPSIS com normalização vetorial (norma euclidiana por coluna).

    Devolve dict com proximidade (0 a 1; maior é melhor), distâncias ao ideal e ao
    anti-ideal e posição (1 = melhor). Aceita valores negativos (ex.: MAC < 0).
    """
    X = np.asarray(matriz, dtype=float)
    m, k = X.shape
    w = _pesos_norm(pesos, k)
    s = _sinais(sentidos, k)
    norma = np.sqrt((X ** 2).sum(axis=0))
    norma[norma == 0] = 1.0
    V = X / norma * w
    Vs = V * s                                    # orientado: maior é sempre melhor
    ideal, anti = Vs.max(axis=0), Vs.min(axis=0)
    d_pos = np.sqrt(((Vs - ideal) ** 2).sum(axis=1))
    d_neg = np.sqrt(((Vs - anti) ** 2).sum(axis=1))
    den = d_pos + d_neg
    c = np.divide(d_neg, den, out=np.full(m, 0.5), where=den > 0)
    return {"proximidade": c, "d_ideal": d_pos, "d_anti_ideal": d_neg, "posicao": posicoes(c)}


# ----------------------------------------------------------------------------
# Kendall
# ----------------------------------------------------------------------------
def kendall_tau(x, y) -> float:
    """Tau-b de Kendall entre duas ordenações (ou pontuações) das mesmas alternativas.

    Para comparar MAC com o ranking multicritério, passe as POSIÇÕES (1 = melhor) dos dois
    lados, ou pontuações com a mesma orientação. Corrige empates (tau-b).
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape or x.ndim != 1 or len(x) < 2:
        raise ValueError("x e y devem ser vetores de mesmo tamanho (>= 2).")
    iu = np.triu_indices(len(x), k=1)
    dx = np.sign(x[:, None] - x[None, :])[iu]
    dy = np.sign(y[:, None] - y[None, :])[iu]
    num = float((dx * dy).sum())                  # concordantes - discordantes
    n0 = len(dx)
    n1 = int((dx == 0).sum())                     # pares empatados em x
    n2 = int((dy == 0).sum())                     # pares empatados em y
    den = np.sqrt((n0 - n1) * (n0 - n2))
    return float(num / den) if den > 0 else float("nan")


# ----------------------------------------------------------------------------
# Amostradores de pesos
# ----------------------------------------------------------------------------
def amostrador_pesos_simplex(k: int) -> Callable:
    """Pesos uniformes no simplex: Dirichlet(1, ..., 1). Ausência total de informação de preferência."""
    alfa = np.ones(k)
    return lambda rng: rng.dirichlet(alfa)


def amostrador_pesos_perfil(perfil, concentracao: float = 50.0) -> Callable:
    """Pesos em torno de um perfil: Dirichlet(concentracao * perfil).

    A média é o próprio perfil; quanto maior a concentração, menor a dispersão
    (desvio-padrão do peso j ~ sqrt(w_j (1 - w_j) / (concentracao + 1))).
    """
    w = np.asarray(perfil, dtype=float)
    w = w / w.sum()
    alfa = np.maximum(concentracao * w, 1e-9)
    return lambda rng: rng.dirichlet(alfa)


# ----------------------------------------------------------------------------
# SMAA
# ----------------------------------------------------------------------------
def smaa(amostrador_de_matriz, amostrador_de_pesos, metodo: Callable, n: int = 10000, seed=None) -> dict:
    """SMAA por simulação (aceitabilidade por posição e pesos centrais).

    amostrador_de_matriz: função rng -> matriz (m x k), ou uma matriz fixa (array/DataFrame);
    amostrador_de_pesos: função rng -> pesos (k), ou None (uniforme no simplex);
    metodo: função (matriz, pesos) -> pontuação por alternativa (MAIOR é melhor),
            ex.: lambda X, w: promethee2(X, w, sentidos, funcoes)['fluxo_liquido'];
    n: número de iterações; seed: semente ou numpy.random.Generator.

    Devolve dict com:
      aceitabilidade: (m x m), b[i, r] = fração das iterações em que a alternativa i ficou na posição r+1
                      (cada linha e cada coluna somam 1);
      pesos_centrais: (m x k), média dos pesos nas iterações em que a alternativa i ficou em 1º (NaN se nunca);
      posicao_media:  (m,), posição média de cada alternativa;
      n: iterações.
    """
    rng = seed if isinstance(seed, np.random.Generator) else np.random.default_rng(seed)
    if callable(amostrador_de_matriz):
        gera_matriz = amostrador_de_matriz
    else:
        fixa = np.asarray(amostrador_de_matriz, dtype=float)
        gera_matriz = lambda _rng: fixa
    X0 = np.asarray(gera_matriz(rng), dtype=float)
    m, k = X0.shape
    if amostrador_de_pesos is None:
        amostrador_de_pesos = amostrador_pesos_simplex(k)
    contagem = np.zeros((m, m))
    soma_pesos = np.zeros((m, k))
    vezes_primeiro = np.zeros(m)
    idx = np.arange(m)
    for it in range(n):
        X = X0 if it == 0 else np.asarray(gera_matriz(rng), dtype=float)
        w = np.asarray(amostrador_de_pesos(rng), dtype=float)
        pont = np.asarray(metodo(X, w), dtype=float)
        # empates desfeitos ao acaso, para não favorecer a ordem de entrada
        ordem = np.lexsort((rng.random(m), -pont))
        contagem[ordem, idx] += 1.0
        soma_pesos[ordem[0]] += w
        vezes_primeiro[ordem[0]] += 1
    acc = contagem / n
    with np.errstate(invalid="ignore", divide="ignore"):
        centrais = np.where(vezes_primeiro[:, None] > 0, soma_pesos / vezes_primeiro[:, None], np.nan)
    pos_media = (acc * np.arange(1, m + 1)).sum(axis=1)
    return {"aceitabilidade": acc, "pesos_centrais": centrais, "posicao_media": pos_media, "n": n}


# ----------------------------------------------------------------------------
# Monte Carlo da MACC
# ----------------------------------------------------------------------------
# PREMISSAS PROVISÓRIAS (trocar pelas fichas do Anexo III e pelas distribuições definitivas):
PREMISSAS_MC = {
    "taxa_desconto_min": 0.06,      # taxa de desconto real ~ Uniforme(6%, 10%), comum a todas as medidas
    "taxa_desconto_max": 0.10,
    "taxa_desconto_base": 0.08,     # taxa atribuída ao MAC de referência (ponto médio; a conferir no relatório)
    "preco_energia_amplitude": 0.30,  # fator de preço de energia ~ Triangular(0,7; 1; 1,3), comum a todas
    "fator_tecnico_amplitude": 0.20,  # fator técnico ~ Triangular(0,8; 1; 1,2), independente por medida
    "vida_util_anos": 20,           # vida útil padrão quando a medida não traz a coluna vida_util
    "kappa_mac_negativo": 1.0,      # MAC < 0: custo anualizado de capital = kappa x |custo líquido|
    "eps_energia_alta": 0.5,        # MAC >= 0, setores Transportes e Energia: economia de energia = eps x custo líquido
    "eps_energia_baixa": 0.1,       # MAC >= 0, demais setores
}


def _frc(taxa, vida):
    """Fator de recuperação de capital."""
    taxa = np.asarray(taxa, dtype=float)
    return taxa * (1 + taxa) ** vida / ((1 + taxa) ** vida - 1)


def decomposicao_custo(medidas: pd.DataFrame, premissas: dict | None = None) -> pd.DataFrame:
    """Decomposição PROVISÓRIA do custo líquido anual de cada medida em capital e energia.

    A Tabela 2 só traz MAC e abatimento. Para propagar incertezas sem as fichas, o custo
    líquido anual C0 = MAC x abatimento é escrito como C0 = K0 - E0, com
      K0 = custo anualizado de capital e O&M não energético (>= 0, sensível à taxa de desconto);
      E0 = economia líquida anual de energia (>= 0, sensível ao preço de energia e ao fator técnico).
    Regra provisória: MAC < 0 -> K0 = kappa.|C0| e E0 = (1 + kappa).|C0|;
                      MAC >= 0 -> E0 = eps.C0 e K0 = (1 + eps).C0, com eps maior em transportes e energia.
    Colunas opcionais em `medidas` que substituem a regra: custo_capital_anual, economia_energia_anual, vida_util.
    """
    p = {**PREMISSAS_MC, **(premissas or {})}
    df = medidas.copy()
    c0 = df["mac"].to_numpy(float) * df["abatimento"].to_numpy(float)
    setor = df["setor"].astype(str) if "setor" in df else pd.Series([""] * len(df))
    alta = setor.str.contains("Transportes|Energia", case=False, regex=True).to_numpy()
    eps = np.where(alta, p["eps_energia_alta"], p["eps_energia_baixa"])
    k0 = np.where(c0 < 0, p["kappa_mac_negativo"] * np.abs(c0), (1 + eps) * c0)
    e0 = np.where(c0 < 0, (1 + p["kappa_mac_negativo"]) * np.abs(c0), eps * c0)
    if "custo_capital_anual" in df and "economia_energia_anual" in df:
        tem = df["custo_capital_anual"].notna() & df["economia_energia_anual"].notna()
        k0 = np.where(tem, df["custo_capital_anual"], k0)
        e0 = np.where(tem, df["economia_energia_anual"], e0)
    vida = df["vida_util"].fillna(p["vida_util_anos"]).to_numpy(float) if "vida_util" in df \
        else np.full(len(df), float(p["vida_util_anos"]))
    return pd.DataFrame({"id": df["id"].to_numpy(), "custo_liquido_anual": c0, "custo_capital_anual": k0,
                         "economia_energia_anual": e0, "vida_util": vida})


def monte_carlo_macc(medidas: pd.DataFrame, n: int = 5000, seed=None, premissas: dict | None = None) -> dict:
    """Monte Carlo PROVISÓRIO do MAC e do abatimento por medida (alimenta C1 e C2 na SMAA).

    medidas: DataFrame com colunas id, mac (R$/tCO2e), abatimento (tCO2e/ano) e, se houver, setor.

    DISTRIBUIÇÕES ASSUMIDAS — TODAS PROVISÓRIAS (não vêm das fichas; ver PREMISSAS_MC):
      - taxa de desconto r ~ Uniforme(6%, 10%), um sorteio por iteração, comum a todas as medidas;
      - fator de preço de energia fp ~ Triangular(1 - 0,30; 1; 1 + 0,30), um sorteio por iteração, comum a todas
        (choque de preço sistêmico: correlação perfeita entre medidas);
      - fator técnico ft ~ Triangular(1 - 0,20; 1; 1 + 0,20), independente por medida e iteração
        (desempenho físico: multiplica o abatimento e a economia de energia).
    Modelo reduzido (ver decomposicao_custo):
      abatimento_s = abatimento_0 . ft
      custo_s      = K0 . FRC(r, vida) / FRC(r_base, vida)  -  E0 . fp . ft
      MAC_s        = custo_s / abatimento_s
    No ponto central (r = r_base, fp = ft = 1) o MAC e o abatimento de referência são reproduzidos.

    Devolve dict com: mac (n x m), abatimento (n x m), ids, parametros (DataFrame com r e fp por iteração),
    decomposicao (DataFrame) e premissas (dict).
    """
    p = {**PREMISSAS_MC, **(premissas or {})}
    rng = seed if isinstance(seed, np.random.Generator) else np.random.default_rng(seed)
    dec = decomposicao_custo(medidas, p)
    m = len(dec)
    a0 = medidas["abatimento"].to_numpy(float)
    k0 = dec["custo_capital_anual"].to_numpy(float)
    e0 = dec["economia_energia_anual"].to_numpy(float)
    vida = dec["vida_util"].to_numpy(float)
    r = rng.uniform(p["taxa_desconto_min"], p["taxa_desconto_max"], size=n)
    ap, at = p["preco_energia_amplitude"], p["fator_tecnico_amplitude"]
    fp = rng.triangular(1 - ap, 1.0, 1 + ap, size=n)
    ft = rng.triangular(1 - at, 1.0, 1 + at, size=(n, m))
    razao_frc = _frc(r[:, None], vida[None, :]) / _frc(p["taxa_desconto_base"], vida)[None, :]
    abat = a0[None, :] * ft
    custo = k0[None, :] * razao_frc - e0[None, :] * fp[:, None] * ft
    mac = custo / abat
    return {"mac": mac, "abatimento": abat, "ids": medidas["id"].to_numpy(),
            "parametros": pd.DataFrame({"taxa_desconto": r, "fator_preco_energia": fp}),
            "decomposicao": dec, "premissas": p}
