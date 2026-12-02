"""Testes do módulo mcda.py. Rodar com `pytest test_mcda.py` ou `python test_mcda.py`."""
import numpy as np
import pandas as pd

import mcda


# ---------------- AHP ----------------
def test_ahp_matriz_consistente():
    w = np.array([0.5, 0.3, 0.2])
    A = w[:, None] / w[None, :]
    r = mcda.ahp_pesos(A)
    assert np.allclose(r["pesos"], w, atol=1e-10)
    assert abs(r["lambda_max"] - 3) < 1e-9
    assert abs(r["IC"]) < 1e-9 and abs(r["RC"]) < 1e-9


def test_ahp_exemplo_classico_saaty():
    # Matriz 3x3 clássica de livro-texto na escala de Saaty: [[1, 1/3, 5], [3, 1, 7], [1/5, 1/7, 1]]
    # (valores publicados: lambda_max = 3,065; IC = 0,032; RC = 0,056; pesos 0,279; 0,649; 0,072).
    # Conferência independente pela expressão fechada para n = 3:
    # lambda_max = 1 + g + 1/g, com g = (a12 . a23 / a13)^(1/3) = (7/15)^(1/3)  ->  3,0649;
    # IC = 0,0324; RC = IC / 0,58 = 0,0559; pesos (0,2790; 0,6491; 0,0719).
    A = [[1, 1 / 3, 5], [3, 1, 7], [1 / 5, 1 / 7, 1]]
    r = mcda.ahp_pesos(A)
    g = (7 / 15) ** (1 / 3)
    lam = 1 + g + 1 / g
    assert abs(r["lambda_max"] - lam) < 1e-9
    assert abs(r["lambda_max"] - 3.0649) < 5e-4
    assert abs(r["IC"] - (lam - 3) / 2) < 1e-9
    assert abs(r["RC"] - 0.0559) < 5e-4
    assert np.allclose(r["pesos"], [0.2790, 0.6491, 0.0719], atol=5e-4)
    assert abs(r["pesos"].sum() - 1) < 1e-12


def test_ahp_indices_aleatorios_e_ordem_4():
    assert mcda.INDICE_ALEATORIO_SAATY[3] == 0.58 and mcda.INDICE_ALEATORIO_SAATY[6] == 1.24
    # matriz 4x4 inconsistente: RC = IC / 0,90 e pesos satisfazem A w = lambda_max w
    A = np.array([[1, 2, 4, 9], [1 / 2, 1, 3, 5], [1 / 4, 1 / 3, 1, 2], [1 / 9, 1 / 5, 1 / 2, 1]])
    r = mcda.ahp_pesos(A)
    assert np.allclose(A @ r["pesos"], r["lambda_max"] * r["pesos"], atol=1e-9)
    assert abs(r["RC"] - ((r["lambda_max"] - 4) / 3) / 0.90) < 1e-12
    assert 0 < r["RC"] < 0.10


def test_ahp_rejeita_nao_reciproca():
    try:
        mcda.ahp_pesos([[1, 2], [2, 1]])
    except ValueError:
        return
    raise AssertionError("deveria rejeitar matriz não recíproca")


# ---------------- PROMETHEE II ----------------
def test_promethee2_exemplo_a_mao():
    """Três alternativas, dois critérios, calculado à mão.

    Critério 1: custo (min), função linear q = 10, p = 50, peso 0,6. Valores: A = 100, B = 150, C = 120.
    Critério 2: benefício (max), função usual, peso 0,4. Valores: A = 3, B = 5, C = 3.

    Critério 1 (d = custo do outro - custo próprio):
      P(A,B): d = 50 -> 1;  P(A,C): d = 20 -> (20-10)/40 = 0,25;  P(C,B): d = 30 -> 0,5; demais 0.
    Critério 2: P(B,A) = 1; P(B,C) = 1; demais 0 (A e C empatam).
    Agregada: pi(A,B) = 0,6; pi(A,C) = 0,15; pi(B,A) = 0,4; pi(B,C) = 0,4; pi(C,A) = 0; pi(C,B) = 0,3.
    Fluxos (dividir por m - 1 = 2):
      fi+(A) = 0,375; fi+(B) = 0,400; fi+(C) = 0,150
      fi-(A) = 0,200; fi-(B) = 0,450; fi-(C) = 0,275
      fi(A)  = +0,175; fi(B) = -0,050; fi(C) = -0,125   -> ordem A > B > C
    """
    X = [[100, 3], [150, 5], [120, 3]]
    r = mcda.promethee2(X, [0.6, 0.4], ["min", "max"], [{"tipo": "linear", "q": 10, "p": 50}, "usual"])
    pi_esperada = np.array([[0, 0.6, 0.15], [0.4, 0, 0.4], [0, 0.3, 0]])
    assert np.allclose(r["pi"], pi_esperada, atol=1e-12)
    assert np.allclose(r["fluxo_positivo"], [0.375, 0.400, 0.150], atol=1e-12)
    assert np.allclose(r["fluxo_negativo"], [0.200, 0.450, 0.275], atol=1e-12)
    assert np.allclose(r["fluxo_liquido"], [0.175, -0.050, -0.125], atol=1e-12)
    assert list(r["posicao"]) == [1, 2, 3]
    assert abs(r["fluxo_liquido"].sum()) < 1e-12


def test_promethee2_funcao_em_v_a_mao():
    # Um critério (max), função em V com p = 4: valores 1, 3, 5.
    # P(2,1) = 0,5; P(3,1) = 1; P(3,2) = 0,5 -> fi+ = (0; 0,25; 0,75); fi- = (0,75; 0,25; 0); fi = (-0,75; 0; 0,75)
    r = mcda.promethee2([[1], [3], [5]], [1.0], ["max"], [{"tipo": "v", "p": 4}])
    assert np.allclose(r["fluxo_positivo"], [0, 0.25, 0.75])
    assert np.allclose(r["fluxo_negativo"], [0.75, 0.25, 0])
    assert np.allclose(r["fluxo_liquido"], [-0.75, 0, 0.75])


def test_promethee2_propriedades():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(8, 4))
    w = [1, 2, 3, 4]                                   # pesos não normalizados: normalização interna
    r1 = mcda.promethee2(X, w, ["max", "min", "max", "min"])
    assert abs(r1["fluxo_liquido"].sum()) < 1e-12      # fluxos líquidos somam zero
    # trocar o sentido equivale a trocar o sinal da coluna
    X2 = X.copy(); X2[:, 1] *= -1; X2[:, 3] *= -1
    r2 = mcda.promethee2(X2, w, ["max"] * 4)
    assert np.allclose(r1["fluxo_liquido"], r2["fluxo_liquido"])
    # alternativa dominante fica em primeiro
    X3 = np.vstack([X.max(axis=0) + 1, X])
    assert mcda.promethee2(X3, w, ["max"] * 4)["posicao"][0] == 1


# ---------------- TOPSIS ----------------
def test_topsis_caso_trivial():
    # A domina em tudo (C = 1), B é dominada em tudo (C = 0), M fica no meio.
    X = [[10, 1], [0, 5], [5, 3]]                      # critério 1 max, critério 2 min
    r = mcda.topsis(X, [0.5, 0.5], ["max", "min"])
    assert abs(r["proximidade"][0] - 1) < 1e-12
    assert abs(r["proximidade"][1] - 0) < 1e-12
    assert 0 < r["proximidade"][2] < 1
    assert list(r["posicao"]) == [1, 3, 2]


def test_topsis_a_mao_um_criterio():
    # Um critério (max), valores 3 e 4: norma 5 -> v = 0,6 e 0,8; C = (0; 1). Com um terceiro valor 3,5: C = 0,5.
    r = mcda.topsis([[3.0], [4.0], [3.5]], [1.0], ["max"])
    assert np.allclose(r["proximidade"], [0, 1, 0.5])


# ---------------- Kendall ----------------
def test_kendall_tau():
    assert mcda.kendall_tau([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0
    assert mcda.kendall_tau([1, 2, 3, 4], [4, 3, 2, 1]) == -1.0
    # à mão: x = 1,2,3,4; y = 1,3,2,4 -> 5 concordantes, 1 discordante -> (5-1)/6
    assert abs(mcda.kendall_tau([1, 2, 3, 4], [1, 3, 2, 4]) - 4 / 6) < 1e-12
    # com empates (tau-b): x = 1,2,2,3; y = 1,2,3,4 -> num = 5; den = sqrt(5 . 6)
    assert abs(mcda.kendall_tau([1, 2, 2, 3], [1, 2, 3, 4]) - 5 / np.sqrt(30)) < 1e-12


def test_kendall_tau_confere_com_scipy():
    try:
        from scipy.stats import kendalltau
    except ImportError:                                 # scipy é opcional
        return
    rng = np.random.default_rng(3)
    x = rng.integers(0, 6, size=30); y = rng.integers(0, 6, size=30)
    assert abs(mcda.kendall_tau(x, y) - kendalltau(x, y).statistic) < 1e-12


# ---------------- SMAA ----------------
def _smaa_exemplo(n=2000, seed=7):
    base = np.array([[10, 3, 2], [8, 5, 4], [12, 1, 3], [9, 4, 1], [11, 2, 5]], dtype=float)
    sent = ["min", "max", "max"]
    gera = lambda rng: base + rng.normal(0, 0.5, size=base.shape)
    met = lambda X, w: mcda.promethee2(X, w, sent)["fluxo_liquido"]
    return mcda.smaa(gera, mcda.amostrador_pesos_simplex(3), met, n=n, seed=seed)


def test_smaa_somas():
    r = _smaa_exemplo()
    b = r["aceitabilidade"]
    assert b.shape == (5, 5)
    assert np.allclose(b.sum(axis=1), 1.0)             # cada alternativa ocupa alguma posição
    assert np.allclose(b.sum(axis=0), 1.0)             # cada posição é ocupada por alguma alternativa
    assert np.all(b >= 0)
    validos = ~np.isnan(r["pesos_centrais"]).any(axis=1)
    assert np.allclose(r["pesos_centrais"][validos].sum(axis=1), 1.0)


def test_smaa_reprodutivel_e_dominancia():
    a, b = _smaa_exemplo(n=300, seed=11), _smaa_exemplo(n=300, seed=11)
    assert np.array_equal(a["aceitabilidade"], b["aceitabilidade"])
    # matriz fixa com alternativa dominante: aceitabilidade de 1º lugar = 1 para qualquer peso
    X = np.array([[5, 5, 5], [1, 2, 3], [3, 1, 2]], dtype=float)
    r = mcda.smaa(X, None, lambda M, w: mcda.topsis(M, w, ["max"] * 3)["proximidade"], n=200, seed=1)
    assert r["aceitabilidade"][0, 0] == 1.0
    assert np.allclose(r["pesos_centrais"][0], 1 / 3, atol=0.05)   # centro do simplex
    assert np.isnan(r["pesos_centrais"][1]).all()


def test_amostradores_de_pesos():
    rng = np.random.default_rng(0)
    u = np.array([mcda.amostrador_pesos_simplex(4)(rng) for _ in range(4000)])
    assert np.allclose(u.sum(axis=1), 1) and np.allclose(u.mean(axis=0), 0.25, atol=0.02)
    perfil = [0.5, 0.3, 0.2]
    p = np.array([mcda.amostrador_pesos_perfil(perfil, 50)(rng) for _ in range(4000)])
    assert np.allclose(p.sum(axis=1), 1) and np.allclose(p.mean(axis=0), perfil, atol=0.01)
    assert p.std(axis=0).max() < u.std(axis=0).max()   # mais concentrado que o uniforme


# ---------------- Monte Carlo ----------------
def _medidas():
    return pd.DataFrame({"id": [1, 2, 3], "mac": [-4356.0, 776.0, 293.0], "abatimento": [22248.0, 75701.0, 213305.0],
                         "setor": ["Transportes", "Transportes", "Saneamento"]})


def test_monte_carlo_ponto_central_reproduz_referencia():
    med = _medidas()
    sem_incerteza = {"taxa_desconto_min": 0.08, "taxa_desconto_max": 0.08 + 1e-12,
                     "preco_energia_amplitude": 1e-12, "fator_tecnico_amplitude": 1e-12}
    r = mcda.monte_carlo_macc(med, n=10, seed=0, premissas=sem_incerteza)
    assert np.allclose(r["mac"], med["mac"].to_numpy()[None, :], rtol=1e-8)
    assert np.allclose(r["abatimento"], med["abatimento"].to_numpy()[None, :], rtol=1e-8)


def test_monte_carlo_formas_faixas_e_semente():
    med = _medidas()
    r = mcda.monte_carlo_macc(med, n=4000, seed=42)
    assert r["mac"].shape == (4000, 3) and r["abatimento"].shape == (4000, 3)
    par = r["parametros"]
    assert par["taxa_desconto"].between(0.06, 0.10).all()
    assert par["fator_preco_energia"].between(0.7, 1.3).all()
    razao = r["abatimento"] / med["abatimento"].to_numpy()
    assert razao.min() >= 0.8 and razao.max() <= 1.2
    assert np.allclose(np.median(r["mac"], axis=0), med["mac"], rtol=0.10)
    r2 = mcda.monte_carlo_macc(med, n=4000, seed=42)
    assert np.array_equal(r["mac"], r2["mac"])
    # taxa de desconto maior encarece a medida de MAC positivo intensiva em capital
    assert np.corrcoef(par["taxa_desconto"], r["mac"][:, 2])[0, 1] > 0.5


if __name__ == "__main__":
    testes = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for nome, f in testes:
        f()
        print("ok ", nome)
    print(f"{len(testes)} testes passaram")
