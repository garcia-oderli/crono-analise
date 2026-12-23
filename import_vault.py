"""Importa as notas de tempo padrão de um cofre do Obsidian.

Uso: python import_vault.py "C:\\caminho\\do\\cofre"
Pode ser rodado de novo: estudos já importados são atualizados, não duplicados.
"""
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def read_frontmatter(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines or lines[0] != "---":
        return {}
    data = {}
    for line in lines[1:]:
        if line == "---":
            return data
        key, _, value = line.partition(":")
        value = value.strip()
        try:
            data[key.strip()] = json.loads(value)
        except json.JSONDecodeError:
            data[key.strip()] = value
    return {}


def to_fields(note, meta):
    folder = note[0]
    company = folder.removeprefix("CronoPro - ")
    fictitious = "(dados fictícios)" in company
    company = company.replace("(dados fictícios)", "").strip()

    title = meta["operacao"]
    if meta.get("peca_codigo"):
        title += f" - {meta['peca_codigo']}"

    labels = [
        ("Processo", "processo"), ("Peça", "peca"), ("Máquina", "maquina"),
        ("Identificação da máquina", "maquina_ident"), ("Operador", "operador"),
        ("Ciclos válidos", "ciclos_validos"), ("Tempo médio (s)", "tempo_medio_s"),
        ("Ritmo (%)", "ritmo_pct"), ("Tolerância (%)", "tolerancia_pct"),
        ("Tempo normal (s)", "tempo_normal_s"), ("Capacidade (peças/h)", "capacidade_h"),
    ]
    description = "\n".join(
        f"{label}: {meta[key]}" for label, key in labels if meta.get(key) is not None
    )

    tags = [f"estudo:{meta['estudo_id']}", f"setor:{meta.get('setor')}"]
    if fictitious:
        tags.append("ficticio")

    return {
        "title": title[:200],
        "description": description,
        "category": company[:100],
        "start_time": datetime.fromisoformat(meta["data_calculo"]),
        "standard_time_seconds": meta["tempo_padrao_s"],
        "tags": ",".join(tags),
    }


def main(vault):
    vault = Path(vault).resolve()
    if not vault.is_dir():
        sys.exit(f"Cofre não encontrado: {vault}")

    # O banco usa caminho relativo à pasta do projeto.
    os.chdir(Path(__file__).resolve().parent)
    from database import Base, SessionLocal, engine
    from models.item import TimeEntry

    Base.metadata.create_all(bind=engine)
    created = updated = 0
    with SessionLocal() as db:
        for path in sorted(vault.rglob("*.md")):
            meta = read_frontmatter(path)
            if meta.get("tipo") != "tempo-padrao":
                continue
            fields = to_fields(path.relative_to(vault).parts, meta)
            marker = f"estudo:{meta['estudo_id']},"
            entry = db.query(TimeEntry).filter(TimeEntry.tags.startswith(marker)).first()
            if entry:
                for name, value in fields.items():
                    setattr(entry, name, value)
                updated += 1
            else:
                db.add(TimeEntry(**fields))
                created += 1
        db.commit()
    print(f"{created} criados, {updated} atualizados")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
