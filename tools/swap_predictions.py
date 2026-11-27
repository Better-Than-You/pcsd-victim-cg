"""Build what-if Cynthia variants from the user's swap-prediction CSV.

These are speculative predictions, not confirmed hidden-variant intel. The
source file is ``data/swap_predictions.csv`` and the generated aliases all use
the ``pred_`` prefix so benchmark logs stay attributable. This module never
reads ``CynthiaXCustodia/variants_private/``.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "swap_predictions.csv"

PREDICTION_NOTE = (
    "Speculative user-provided swap predictions; not confirmed hidden intel. "
    "Never tune against variants_private/."
)

# Movesets verified against engine.validator for Gen-4 learnability and
# simulator support. The variants reuse the published Cynthia AI settings and
# change only the roster entries.
PREDICTION_MOVES: Dict[str, List[str]] = {
    "togekiss": ["air-slash", "aura-sphere", "shadow-ball", "flamethrower"],
    "bronzong": ["psychic", "shadow-ball", "earthquake", "flash-cannon"],
    "dusknoir": ["shadow-punch", "ice-punch", "fire-punch", "brick-break"],
    "umbreon": ["dark-pulse", "shadow-ball", "psychic", "swift"],
    "gengar": ["shadow-ball", "energy-ball", "thunderbolt", "focus-blast"],
    "alakazam": ["psychic", "shadow-ball", "energy-ball", "focus-blast"],
    "espeon": ["psychic", "shadow-ball", "signal-beam", "psybeam"],
    "electivire": ["thunder-punch", "ice-punch", "earthquake", "flamethrower"],
    "infernape": ["fire-blast", "focus-blast", "thunder-punch", "earthquake"],
    "gallade": ["ice-punch", "thunder-punch", "brick-break", "shadow-ball"],
    "vaporeon": ["surf", "ice-beam", "shadow-ball", "water-pulse"],
    "lapras": ["surf", "ice-beam", "thunderbolt", "dragon-pulse"],
    "tentacruel": ["surf", "ice-beam", "sludge-bomb", "hydro-pump"],
    "salamence": ["dragon-claw", "aerial-ace", "fire-blast", "earthquake"],
    "dragonite": ["dragon-claw", "aerial-ace", "fire-blast", "earthquake"],
}

# Two explicitly labelled multi-swap scenarios. Slot indexes follow CORE_TEAM
# in official_bench.py: spiritomb, roserade, gastrodon, lucario, milotic,
# garchomp.
COMBO_SPEC: Dict[str, Tuple[Tuple[int, str], ...]] = {
    "pred_first_choice_core": (
        (0, "bronzong"),
        (1, "gengar"),
        (2, "togekiss"),
        (3, "electivire"),
        (4, "vaporeon"),
        (5, "salamence"),
    ),
    "pred_alt_core": (
        (0, "dusknoir"),
        (1, "espeon"),
        (2, "togekiss"),
        (3, "infernape"),
        (4, "lapras"),
        (5, "dragonite"),
    ),
}

Swap = Tuple[int, str]


def _mentioned_species(text: str, choices: Sequence[str]) -> List[str]:
    """Return candidate species mentioned as whole words in ``text``."""
    lower = text.lower()
    return [
        name
        for name in choices
        if re.search(rf"\b{re.escape(name)}\b", lower)
    ]


def _read_rows() -> List[Dict[str, str]]:
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def build_specs(
    core_team: Sequence[Dict[str, Any]],
    *,
    include_combos: bool = True,
) -> Tuple[Dict[str, Tuple[Swap, ...]], List[Dict[str, str]]]:
    """Translate the prediction CSV into official-bench swap specs.

    Returns ``(specs, skipped)``. A candidate is skipped when it is already on
    the canonical core (for example, the CSV's Alakazam prediction would
    duplicate the core Alakazam).
    """
    core_ids = [str(pokemon["species"]).lower() for pokemon in core_team]
    core_index = {species: index for index, species in enumerate(core_ids)}
    specs: Dict[str, Tuple[Swap, ...]] = {}
    skipped: List[Dict[str, str]] = []

    for row in _read_rows():
        public_text = row.get("Public Pokémon", "")
        swap_text = row.get("Most Likely Swap(s)", "")
        public_indices = [
            index
            for species, index in core_index.items()
            if re.search(rf"\b{re.escape(species)}\b", public_text.lower())
        ]
        if not public_indices:
            skipped.append(
                {
                    "public": public_text,
                    "candidate": "",
                    "reason": "no public slot matched the canonical core",
                }
            )
            continue

        for candidate in _mentioned_species(swap_text, list(PREDICTION_MOVES)):
            for index in public_indices:
                if candidate in core_ids:
                    skipped.append(
                        {
                            "public": core_ids[index],
                            "candidate": candidate,
                            "reason": "duplicate of another canonical core species",
                        }
                    )
                    continue
                alias = f"pred_{candidate}_for_{core_ids[index]}"
                specs[alias] = ((index, candidate),)

    if include_combos:
        specs.update(COMBO_SPEC)
    return specs, skipped


def entry(species: str) -> Dict[str, Any]:
    """Return a Cynthia roster entry for a predicted species."""
    return {"species": species, "moves": list(PREDICTION_MOVES[species])}
