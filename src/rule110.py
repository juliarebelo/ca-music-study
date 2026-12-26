import argparse
import random
import time


def init_state(width: int, mode: str = "right", seed: int | None = None) -> list[int]:
    """Cria a configuração inicial (t = 0) do autômato celular 1D."""
    state = [0] * width
    if mode == "right":
        state[-1] = 1  # Regra 110
    elif mode == "center":
        state[width // 2] = 1  # Regras 250, 90 e 30
    elif mode == "random":
        rng = random.Random(seed)
        state = [rng.randint(0, 1) for _ in range(width)]
    else:
        raise ValueError(f"Modo de inicialização inválido: {mode}")
    return state


def step_rule(
    state: list[int],
    rule: int = 110,
    boundary: str = "fixed",
) -> list[int]:
    """Calcula o próximo passo de uma regra elementar (0..255) em tempo O(width)."""
    n = len(state)
    next_state = [0] * n
    for i in range(n):
        if boundary == "periodic":
            left = state[(i - 1) % n]
            right = state[(i + 1) % n]
        else:  # contorno fixo com células externas iguais a 0
            left = state[i - 1] if i > 0 else 0
            right = state[i + 1] if i < n - 1 else 0
        center = state[i]
        pattern = (left << 2) | (center << 1) | right
        next_state[i] = (rule >> pattern) & 1
    return next_state


def simulate_history(
    width: int = 128,
    steps: int = 256,
    rule: int = 110,
    init_mode: str = "random",
    boundary: str = "periodic",
    seed: int | None = None,
    burn_in: int = 0,
) -> list[list[int]]:
    """Simula um autômato celular 1D e retorna matriz (steps x width) após burn_in.

    Reutiliza diretamente `init_state` e `step_rule`.
    """
    if width <= 0:
        raise ValueError("width deve ser maior que 0.")
    if steps <= 0:
        raise ValueError("steps deve ser maior que 0.")
    if not 0 <= rule <= 255:
        raise ValueError("rule deve estar entre 0 e 255.")
    if burn_in < 0:
        raise ValueError("burn_in deve ser maior ou igual a 0.")

    state = init_state(width, mode=init_mode, seed=seed)
    for _ in range(burn_in):
        state = step_rule(state, rule=rule, boundary=boundary)

    history: list[list[int]] = [state]
    for _ in range(1, steps):
        state = step_rule(state, rule=rule, boundary=boundary)
        history.append(state)
    return history


def format_pbm_row(state: list[int], scale: int) -> str:
    if scale == 1:
        return " ".join(str(cell) for cell in state) + "\n"
    return " ".join(str(cell) for cell in state for _ in range(scale)) + "\n"


def simulate_to_pbm(
    width: int = 256,
    steps: int = 128,
    rule: int = 110,
    init_mode: str = "right",
    boundary: str = "fixed",
    scale: int = 1,
    seed: int | None = None,
    out_path: str = "automaton.pbm",
) -> dict[str, float]:
    """Simula usando apenas o estado anterior (O(width) de memória) e grava o PBM."""
    state = init_state(width, mode=init_mode, seed=seed)

    initial_density = sum(state) / width
    final_density = initial_density
    density_sum = initial_density
    activity_sum = 0.0

    img_width = width * scale
    img_height = steps * scale

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"P1\n{img_width} {img_height}\n")
        f.write(format_pbm_row(state, scale) * scale)

        for _ in range(1, steps):
            next_state = step_rule(state, rule=rule, boundary=boundary)
            changed = sum(a != b for a, b in zip(state, next_state))
            activity_sum += changed / width

            state = next_state
            row_density = sum(state) / width
            density_sum += row_density
            final_density = row_density

            f.write(format_pbm_row(state, scale) * scale)

    avg_activity = activity_sum / (steps - 1) if steps > 1 else 0.0
    return {
        "initial_density": initial_density,
        "final_density": final_density,
        "avg_density": density_sum / steps,
        "avg_activity": avg_activity,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulador de Autômato Celular 1D")
    parser.add_argument("--width", type=int, default=256, help="Número de células")
    parser.add_argument("--steps", type=int, default=128, help="Número de gerações")
    parser.add_argument("--rule", type=int, default=110, help="Regra elementar (0..255)")
    parser.add_argument(
        "--init",
        choices=["right", "center", "random"],
        default="right",
        help="Condição inicial: right (Regra 110), center (slides) ou random",
    )
    parser.add_argument(
        "--boundary",
        choices=["fixed", "periodic"],
        default="fixed",
        help="Contorno: fixed (bordas = 0) ou periodic (anel)",
    )
    parser.add_argument(
        "--scale",
        type=int,
        default=1,
        help="Fator de escala inteiro para cada célula na imagem PBM",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Semente aleatória (usada com --init random)",
    )
    parser.add_argument("--out", type=str, default="automaton.pbm", help="Arquivo PBM de saída")
    args = parser.parse_args()

    if args.width <= 0:
        parser.error("--width deve ser maior que 0.")
    if args.steps <= 0:
        parser.error("--steps deve ser maior que 0.")
    if not 0 <= args.rule <= 255:
        parser.error("--rule deve estar entre 0 e 255.")
    if args.scale <= 0:
        parser.error("--scale deve ser maior que 0.")

    start = time.perf_counter()
    metrics = simulate_to_pbm(
        width=args.width,
        steps=args.steps,
        rule=args.rule,
        init_mode=args.init,
        boundary=args.boundary,
        scale=args.scale,
        seed=args.seed,
        out_path=args.out,
    )
    elapsed_ms = (time.perf_counter() - start) * 1000

    print(
        f"Regra {args.rule} ({args.rule:08b}₂) | largura={args.width} | "
        f"passos={args.steps} | init={args.init} | contorno={args.boundary}"
    )
    print(
        f"Densidade inicial: {metrics['initial_density']:.3f} | "
        f"média: {metrics['avg_density']:.3f} | "
        f"final: {metrics['final_density']:.3f}"
    )
    print(f"Atividade média (células alteradas/passo): {metrics['avg_activity']:.3f}")
    print(f"Tempo: {elapsed_ms:.2f} ms | Imagem salva em: {args.out}")


if __name__ == "__main__":
    main()
