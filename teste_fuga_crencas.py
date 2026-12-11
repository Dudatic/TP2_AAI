"""Teste isolado das perceções para as regras laterais do modelo 6 do TP1."""

import game_engine


ORDEM_RELATIVA = ("front", "right", "left", "behind")
# Nestes cenários, o Pac-Man está voltado para cima.
DIRECAO_ABSOLUTA = {"front": "up", "right": "right", "left": "left", "behind": "down"}
ORIGEM = (3, 3)
LIMIAR = 0.5
ALCANCE_URGENTE = 3
MAPA = (
    "%%%%%%%",
    "%%% %%%",
    "%%% %%%",
    "%     %",
    "%  %  %",
    "%     %",
    "%%%%%%%",
)


def zona_em_linha(direcao, indices):
    """Enumera as células do raio urgente, até à primeira parede."""
    for distancia in range(1, ALCANCE_URGENTE + 1):
        celula = game_engine.compute_new_pos(ORIGEM, direcao, distancia)
        if celula not in indices:
            break
        yield celula


def escolhe_direcao(perigo, pontos_de_pastilhas, legais):
    """Exercita os ramos do modelo 6 usados nestes cenários."""
    if any(perigo.values()):
        # Num cruzamento, o modelo 6 tenta primeiro recolher comida em segurança.
        rotas_seguras_com_pastilhas = [
            direcao for direcao in legais
            if not perigo[direcao] and pontos_de_pastilhas.get(direcao, 0) > 0
        ]
        if len(legais) >= 3 and rotas_seguras_com_pastilhas:
            return max(rotas_seguras_com_pastilhas, key=pontos_de_pastilhas.get)
        if perigo["left"] and "right" in legais:
            return "right"
        if perigo["right"] and "left" in legais:
            return "left"
    if len(legais) < 3:
        return legais[0]
    return max(legais, key=lambda direcao: pontos_de_pastilhas.get(direcao, 0))


def simula_cenario(massas, pontos_de_pastilhas, paredes=()):
    grelha = [list(linha) for linha in MAPA]
    for x, y in paredes:
        grelha[y][x] = game_engine.WALL
    valid_positions = [
        (x, y) for y, linha in enumerate(grelha) for x, celula in enumerate(linha)
        if celula != game_engine.WALL
    ]
    indices = {celula: indice for indice, celula in enumerate(valid_positions)}
    belief = [0.0] * len(valid_positions)
    for celula, massa in massas.items():
        belief[indices[celula]] = massa

    direcoes_absolutas = game_engine.get_valid_directions(
        ORIGEM, grelha, (len(grelha[0]), len(grelha))
    )
    legais = [
        relativa for relativa in ORDEM_RELATIVA
        if DIRECAO_ABSOLUTA[relativa] in direcoes_absolutas
    ]
    probabilidades = {
        relativa: sum(
            belief[indices[celula]]
            for celula in zona_em_linha(DIRECAO_ABSOLUTA[relativa], indices)
        )
        for relativa in ORDEM_RELATIVA
    }
    perigo = {direcao: massa >= LIMIAR for direcao, massa in probabilidades.items()}
    direcao = escolhe_direcao(perigo, pontos_de_pastilhas, legais)
    return direcao, perigo["left"], perigo["right"], probabilidades


def run_cases():
    seguro = {(2, 5): 1.0}
    esquerda = {(2, 3): 0.4, (1, 3): 0.5, (2, 5): 0.1}
    direita = {(4, 3): 0.4, (5, 3): 0.5, (2, 5): 0.1}
    casos = [
        ("Perigo à esquerda", esquerda, {}, (), ("right", True, False)),
        ("Perigo à direita", direita, {}, (), ("left", False, True)),
        ("Pastilha à esquerda sem perigo", seguro, {"left": 1}, (), ("left", False, False)),
        ("Pastilha à direita sem perigo", seguro, {"right": 1}, (), ("right", False, False)),
        ("Pastilha em frente com perigo à esquerda", esquerda, {"front": 1}, (), ("front", True, False)),
        ("Parede", {(1, 3): 0.9, (2, 5): 0.1}, {}, ((2, 3),), ("front", False, False)),
    ]
    for nome, massas, pontos, paredes, esperado in casos:
        direcao, perigo_esquerda, perigo_direita, probabilidades = simula_cenario(
            massas, pontos, paredes
        )
        yield nome, esperado, (direcao, perigo_esquerda, perigo_direita), probabilidades


if __name__ == "__main__":
    falhou = False
    for nome, esperado, obtido, probabilidades in run_cases():
        passou = esperado == obtido
        falhou |= not passou
        estado = "OK" if passou else "FALHOU"
        print(f"{nome}: esperado={esperado}; obtido={obtido}; {estado}")
        print(f"  Probabilidades por direção: {probabilidades}")
    raise SystemExit(int(falhou))
