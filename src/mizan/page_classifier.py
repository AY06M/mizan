"""Classifieur de pages : régression logistique sur le texte (TF-IDF).

Modèle choisi à l'étape C (eval/classifieur_pages.md) : un TF-IDF commun
(mots d'au moins deux lettres, chiffres ignorés, unigrammes et bigrammes,
min_df = 2, échelle sous-linéaire) et une régression logistique par état
(bilan actif, bilan passif, CPC), classes équilibrées, C = 1. Le TF-IDF ne
dépend pas des étiquettes : un seul vectoriseur sert aux trois états, ce qui
revient exactement aux trois pipelines évalués.

scikit-learn est une dépendance principale, mais ce module ne l'importe qu'à
l'usage et lève ClassifierUnavailable s'il manque (mode règles toujours possible).

Sécurité du chargement : joblib exécute du code en lisant un fichier. Le modèle
n'est chargé que si son empreinte SHA-256 est celle du modèle qui a passé le test
v0.5 ; un autre fichier est refusé. Une version de scikit-learn différente de
celle de l'entraînement donne un avertissement.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
import warnings
from pathlib import Path

ETATS = ("actif", "passif", "cpc")
MODELE_PAR_DEFAUT = Path(__file__).resolve().parents[2] / "models" / "pages_tfidf.joblib"
# Modèle qui a passé l'évaluation v0.5 sur le jeu de test (eval/journal.md).
EMPREINTE_MODELE = "eb2cf05ac543b027d786e9a83a8c832bcd1ffe3206116520b3c2fe1f2056db28"
VERSION_SKLEARN_MODELE = "1.9.1"


class ClassifierUnavailable(RuntimeError):
    """scikit-learn absent ou modèle introuvable."""


def _sklearn():
    try:
        import joblib
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
    except ImportError as exc:  # pragma: no cover - dépend de l'environnement
        raise ClassifierUnavailable(
            "Le repérage par classifieur demande scikit-learn : pip install -e . "
            "(ou utilisez --reperage regles)"
        ) from exc
    return joblib, TfidfVectorizer, LogisticRegression


def sans_chiffres(text: str) -> str:
    """Texte en minuscules, sans accents ni chiffres (prétraitement du TF-IDF)."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\d", " ", text)


def nouveau_vectoriseur():
    _, TfidfVectorizer, _ = _sklearn()
    return TfidfVectorizer(preprocessor=sans_chiffres, token_pattern=r"(?u)\b[a-z]{2,}\b",
                           ngram_range=(1, 2), min_df=2, sublinear_tf=True)


def nouvelle_logistique():
    _, _, LogisticRegression = _sklearn()
    return LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000)


class PageClassifier:
    """Probabilité, pour chaque page, d'être le bilan actif, le bilan passif ou le CPC."""

    def __init__(self, vectorizer, models: dict):
        self.vectorizer = vectorizer
        self.models = models

    @classmethod
    def train(cls, texts: list[str], labels: dict[str, list[int]]) -> "PageClassifier":
        vectorizer = nouveau_vectoriseur()
        X = vectorizer.fit_transform(texts)
        models = {e: nouvelle_logistique().fit(X, labels[e]) for e in ETATS}
        return cls(vectorizer, models)

    def scores(self, pages: list[str]) -> dict[str, list[float]]:
        X = self.vectorizer.transform(pages)
        return {e: [float(p) for p in self.models[e].predict_proba(X)[:, 1]] for e in ETATS}

    def save(self, path: str | Path) -> None:
        joblib, _, _ = _sklearn()
        import sklearn
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"vectorizer": self.vectorizer, "models": self.models,
                     "sklearn": sklearn.__version__}, path, compress=3)

    @classmethod
    def load(cls, path: str | Path | None = None,
             empreinte: str = EMPREINTE_MODELE) -> "PageClassifier":
        """Charge un modèle après avoir vérifié son empreinte SHA-256 (refusé sinon)."""
        joblib, _, _ = _sklearn()
        path = Path(path or MODELE_PAR_DEFAUT)
        if not path.is_file():
            raise ClassifierUnavailable(
                f"Modèle introuvable : {path}. Régénérez-le : python scripts/train_page_model.py")
        found = sha256(path)
        if found != empreinte:
            raise ClassifierUnavailable(
                f"Modèle refusé : empreinte SHA-256 {found} au lieu de {empreinte} "
                f"({path}). Un modèle joblib exécute du code au chargement : seul le "
                f"modèle évalué est accepté.")
        import sklearn
        if sklearn.__version__ != VERSION_SKLEARN_MODELE:
            warnings.warn(
                f"scikit-learn {sklearn.__version__} installé ; le modèle a été entraîné "
                f"avec la version {VERSION_SKLEARN_MODELE}. Les probabilités peuvent différer.",
                stacklevel=2)
        data = joblib.load(path)
        return cls(data["vectorizer"], data["models"])


def sha256(path: str | Path) -> str:
    """Empreinte SHA-256 d'un fichier."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()
