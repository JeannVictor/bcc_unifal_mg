"""Gera grupoN_dce540_vendas.zip só com os fontes (e o relatório em PDF, se existir).

Uso: python empacotar.py --grupo 3 [--relatorio relatorio.pdf]
Não inclui saida/, .venv/, CSVs gerados, checkpoints nem __pycache__.
"""
import argparse
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ARQUIVOS = ["projeto_vendas.ipynb", "docker-compose.yml", "produtor_vendas.py", "requirements.txt",
            "README.md", "empacotar.py", "dados/catalogo_produtos.csv"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grupo", required=True, help="número do grupo (N em grupoN_dce540_vendas.zip)")
    ap.add_argument("--relatorio", help="PDF do relatório (até 6 páginas)")
    a = ap.parse_args()

    itens = [RAIZ / f for f in ARQUIVOS]
    itens += sorted((RAIZ / "src").glob("*.py"))
    if a.relatorio:
        pdf = Path(a.relatorio)
        if pdf.suffix.lower() != ".pdf" or not pdf.exists():
            raise SystemExit(f"Relatório inválido: {pdf}")
        itens.append(pdf.resolve())
    faltando = [str(p) for p in itens if not p.exists()]
    if faltando:
        raise SystemExit(f"Arquivos ausentes: {faltando}")

    destino = RAIZ / f"grupo{a.grupo}_dce540_vendas.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for p in itens:
            nome = p.relative_to(RAIZ) if p.is_relative_to(RAIZ) else Path(p.name)
            z.write(p, nome.as_posix())
    print(f"{destino.name}: {len(itens)} arquivos, {destino.stat().st_size / 1024:.0f} KB")
    for p in itens:
        print("  ", p.relative_to(RAIZ) if p.is_relative_to(RAIZ) else p.name)
    if not a.relatorio:
        print("Atenção: relatório PDF não incluído (use --relatorio).")


if __name__ == "__main__":
    main()
