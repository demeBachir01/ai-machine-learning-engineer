"""Tests unitaires des fonctions de nettoyage (critere d'acceptation n°8)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nettoyage import (parse_prix, parse_surface, parse_date, charger_referentiels,
                       normaliser_categorie, normaliser_commune, normaliser_region,
                       normaliser_statut, supprimer_doublons_id)

REF = charger_referentiels(str(Path(__file__).resolve().parents[1] / "referentiels"))


def test_prix_formats_normalisables():
    assert parse_prix("26 620 000") == (26620000.0, "corrige")        # espaces
    assert parse_prix("65575000 FCFA") == (65575000.0, "corrige")     # suffixe FCFA
    assert parse_prix("147.52 millions") == (147520000.0, "corrige")  # unite explicite
    assert parse_prix(43758000) == (43758000.0, "ok")                 # deja un nombre


def test_prix_non_convertibles_donnent_nan():
    for v in ["à négocier", "None FCFA", "N/A"]:
        val, etat = parse_prix(v)
        assert np.isnan(val) and etat == "echec"
    assert parse_prix(None)[1] == "absent"


def test_surface_virgule_et_texte():
    assert parse_surface("367,4") == (367.4, "corrige")
    val, etat = parse_surface("quatre-vingt")        # non convertible de facon fiable
    assert np.isnan(val) and etat == "echec"


def test_dates_iso_jjmmaaaa_et_impossible():
    assert parse_date("2023-12-16")[0] == pd.Timestamp("2023-12-16")
    assert parse_date("02/12/2023")[0] == pd.Timestamp("2023-12-02")   # JJ/MM/AAAA
    assert pd.isna(parse_date("32/13/2024")[0])                        # impossible


def test_categorie_synonyme_et_casse():
    assert normaliser_categorie("appart", REF)[0] == "Appartement"
    assert normaliser_categorie("LOCAL COMMERCIAL", REF)[0] == "Local commercial"
    assert normaliser_categorie("château", REF)[1] == "hors_referentiel"


def test_mojibake_repare_par_referentiel():
    assert normaliser_commune("Lingu\ufffdre", REF) == ("Linguère", "mojibake_repare")
    assert normaliser_region("Thi\ufffds", REF) == ("Thiès", "mojibake_repare")
    assert normaliser_commune("KEUR MASSAR", REF)[0] == "Keur Massar"   # casse


def test_statuts_alignes():
    for v in ["Vendu", "VENDU", "Vente conclue", "Acte signé"]:
        assert normaliser_statut(v) == "Vendu"


def test_doublon_id_identique_supprime():
    ligne = dict(source="plateforme", id="PLT-1", date=pd.Timestamp("2024-01-01"),
                 type_transaction="vente", categorie="Villa", region="Dakar", commune="Dakar",
                 prix=1e8, surface=200.0, statut="Vendu", corrections="")
    df = pd.DataFrame([ligne, ligne])
    out, exacts, arbitres = supprimer_doublons_id(df)
    assert len(out) == 1 and exacts == 1 and arbitres == 0
