"""Ponto de entrada de 1 comando para reproduzir experimentos, áudio, testes e figuras."""

from __future__ import annotations

import importlib
import sys

REQUIRED_PACKAGES = ("numpy", "scipy", "matplotlib", "mido")


def check_dependencies() -> tuple[list[str], list[str]]:
    installed: list[str] = []
    missing: list[str] = []
    for pkg in REQUIRED_PACKAGES:
        try:
            importlib.import_module(pkg)
            installed.append(pkg)
        except ImportError:
            missing.append(pkg)
    return installed, missing


def main() -> None:
    installed, missing = check_dependencies()
    print(f"Pacotes encontrados: {', '.join(installed) if installed else 'nenhum'}")
    if missing:
        print(f"AVISO — pacotes ausentes: {', '.join(missing)}")
        print("Para execução completa (testes inferenciais, figuras 300 dpi e backend mido):")
        print(f"  pip install {' '.join(missing)}")
        print("Prosseguindo com fallbacks em Python puro quando disponíveis...\n")

    from src.run_experiments import run_all_experiments
    run_all_experiments()

    if "numpy" in installed and "matplotlib" in installed:
        from src.plot_figures import main as plot_main
        plot_main()
    else:
        print(
            "\nFiguras 300 dpi puladas porque 'numpy' e/ou 'matplotlib' estão ausentes. "
            "Instale com: pip install numpy matplotlib"
        )


if __name__ == "__main__":
    main()
