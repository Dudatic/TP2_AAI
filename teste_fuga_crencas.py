"""Teste isolado da adaptação de uma regra de fuga do TP1 para crenças."""

# A ordem relativa usada no TP1: frente, direita, esquerda, trás.
ORDEM_RELATIVA = ("front", "right", "left", "behind")
LIMIAR = 0.5


def probabilidade_na_zona(belief, cells):
    """Soma a crença nas células visíveis da zona, parando antes de paredes."""
    return sum(belief.get(cell, 0.0) for cell in cells)


def zona_em_linha(origin, delta, walls=(), width=7, height=7, max_range=3):
    """Replica a linha de visão do TP1: células 1..range, sem atravessar parede."""
    x, y = origin
    cells = []
    for distance in range(1, max_range + 1):
        cell = (x + delta[0] * distance, y + delta[1] * distance)
        if not (0 <= cell[0] < width and 0 <= cell[1] < height) or cell in walls:
            break
        cells.append(cell)
    return cells


def perigo(belief, cells):
    return probabilidade_na_zona(belief, cells) >= LIMIAR


def escolhe_direcao(left_danger, right_danger, pellets, legal=("left", "right")):
    """Regra escolhida: ghost_left urgente -> right; simetria -> left.

    Sem perigo, segue pontuação das pastilhas, com a prioridade TP1
    front, right, left, behind (aqui só existem saídas left e right).
    """
    if left_danger and "right" in legal:
        return "right"
    if right_danger and "left" in legal:
        return "left"
    return max(legal, key=lambda direction: (pellets.get(direction, 0),
                 -ORDEM_RELATIVA.index(direction)))


def run_cases():
    pacman = (3, 3)
    left_cells = zona_em_linha(pacman, (-1, 0))
    right_cells = zona_em_linha(pacman, (1, 0))
    # As mesmas pastilhas nos dois casos de perigo.
    pellets = {"left": 1, "right": 0}

    left_belief = {(2, 3): 0.9, (6, 6): 0.1}
    right_belief = {(4, 3): 0.9, (6, 6): 0.1}
    cases = []

    left_danger = perigo(left_belief, left_cells)
    right_danger = perigo(left_belief, right_cells)
    action = escolhe_direcao(left_danger, right_danger, pellets)
    cases.append(("Perigo à esquerda", True, left_danger and action == "right",
                  {"P(esquerda)": probabilidade_na_zona(left_belief, left_cells),
                   "P(direita)": probabilidade_na_zona(left_belief, right_cells),
                   "direção": action}))

    left_danger = perigo(right_belief, left_cells)
    right_danger = perigo(right_belief, right_cells)
    action = escolhe_direcao(left_danger, right_danger, pellets)
    cases.append(("Perigo à direita", True, not left_danger and right_danger and action == "left",
                  {"P(esquerda)": probabilidade_na_zona(right_belief, left_cells),
                   "P(direita)": probabilidade_na_zona(right_belief, right_cells),
                   "direção": action}))

    safe_belief = {(6, 6): 1.0}
    action = escolhe_direcao(perigo(safe_belief, left_cells),
                             perigo(safe_belief, right_cells),
                             {"left": 0, "right": 1})
    cases.append(("Prioridade das pastilhas", "right", action,
                  {"P(esquerda)": probabilidade_na_zona(safe_belief, left_cells),
                   "P(direita)": probabilidade_na_zona(safe_belief, right_cells),
                   "direção": action}))

    wall = (2, 3)
    behind_wall = zona_em_linha(pacman, (-1, 0), walls=(wall,))
    wall_belief = {(1, 3): 0.9, (6, 6): 0.1}
    observed = probabilidade_na_zona(wall_belief, behind_wall)
    cases.append(("Parede", 0.0, observed,
                  {"células visíveis à esquerda": left_cells,
                   "células após aplicar parede": behind_wall,
                   "massa atrás da parede": observed}))
    return cases


if __name__ == "__main__":
    for name, expected, obtained, details in run_cases():
        status = "OK" if expected == obtained else "FALHOU"
        print(f"{name}: esperado={expected!r}; obtido={obtained!r}; {status}")
        print(f"  {details}")
