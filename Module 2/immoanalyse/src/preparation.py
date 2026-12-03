"""
preparation.py - construction des features candidates (comp 6A) et passage
d'une ligne BRUTE (n'importe laquelle des 5 sources) vers l'entree du modele (comp 9).
Tout ici est DETERMINISTE : aucun parametre n'est appris sur les donnees.
"""
import numpy as np
import pandas as pd
from nettoyage import standardiser

DAKAR = (14.7167, -17.4677)       # latitude, longitude du centre de Dakar


def haversine_km(lat, lon, lat0=DAKAR[0], lon0=DAKAR[1]):
    """Distance a vol d'oiseau (km) entre (lat, lon) et Dakar."""
    lat, lon, lat0, lon0 = map(np.radians, (lat, lon, lat0, lon0))
    a = np.sin((lat - lat0) / 2) ** 2 + np.cos(lat0) * np.cos(lat) * np.sin((lon - lon0) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def construire_features(df, ref):
    """df : tableau standardise (colonnes categorie, type_transaction, region, surface, date).
    Retourne les colonnes candidates. Aucun apprentissage -> pas de fuite possible ici."""
    geo = ref["geo"].groupby("region")[["lat_centre", "lon_centre"]].first()
    lat = df["region"].map(geo["lat_centre"]); lon = df["region"].map(geo["lon_centre"])
    d = pd.to_datetime(df["date"])
    return pd.DataFrame({
        "categorie": df["categorie"].values,
        "type_transaction": df["type_transaction"].values,
        "region": df["region"].values,
        "surface": df["surface"].values,                       # brute : log1p est dans le pipeline
        "annee": d.dt.year.values,
        "mois": d.dt.month.values,
        "distance_dakar_km": haversine_km(lat, lon).values,
        "categorie_x_type": (df["categorie"].astype(str) + "|" + df["type_transaction"].astype(str)).values,
    }, index=df.index)


def preparer_ligne_brute(source, brut, ref):
    """Une (ou plusieurs) lignes brutes d'UNE source -> features du modele.
    Reutilise exactement les memes fonctions que le nettoyage (pas de logique cachee)."""
    std = standardiser(brut, source, ref)
    return construire_features(std, ref), std
