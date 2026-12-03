"""
nettoyage.py - fonctions de nettoyage ImmoAnalyse (comp 3)
Chaque fonction fait UNE chose simple, pour pouvoir la tester et l'expliquer.
"""
import re
import unicodedata
from datetime import datetime

import numpy as np
import pandas as pd

FFFD = "\ufffd"   # caractere de remplacement (mojibake)
DATE_REFERENCE = pd.Timestamp("2026-01-15")   # Date_export (feuille Params d'agence)


# ------------------------------------------------------------------
# 1. Outils de texte
# ------------------------------------------------------------------
def sans_accent(texte):
    """'Thiès ' -> 'thies' : minuscules, sans accents, sans espaces en trop."""
    if texte is None or (isinstance(texte, float) and np.isnan(texte)):
        return ""
    t = unicodedata.normalize("NFKD", str(texte))
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip().casefold()


# ------------------------------------------------------------------
# 2. Prix : texte -> nombre
# ------------------------------------------------------------------
MARQUEURS_VIDES = {"", "n/a", "na", "none", "null", "nan", "a negocier", "none fcfa", "nan fcfa"}


def parse_prix(v):
    """Retourne (valeur_float_ou_nan, etat).
    etat : 'ok' (deja nombre) | 'corrige' (texte converti) | 'echec' (non convertible) | 'absent'."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan, "absent"
    if isinstance(v, (int, float, np.integer, np.floating)):
        return float(v), "ok"
    s = sans_accent(v)
    if s in MARQUEURS_VIDES:
        return np.nan, "echec"
    # suffixe 'millions' : unite explicite -> x 1 000 000  (ex. '147.52 millions')
    m = re.fullmatch(r"([\d\s.,]+?)\s*millions?", s)
    if m:
        nombre = m.group(1).replace(" ", "").replace(",", ".")
        try:
            return float(nombre) * 1_000_000, "corrige"
        except ValueError:
            return np.nan, "echec"
    if re.fullmatch(r"\d+(\.\d+)?", s):          # texte deja propre : simple lecture
        return float(s), "ok"
    s = re.sub(r"\s*fcfa\s*$", "", s)          # enleve le suffixe FCFA
    s = s.replace(" ", "")                      # separateur de milliers = espace
    if re.fullmatch(r"\d{1,3}(,\d{3})+", s):    # separateur de milliers = virgule
        s = s.replace(",", "")
    s = s.replace(",", ".")                     # sinon virgule = decimale
    try:
        return float(s), "corrige"
    except ValueError:
        return np.nan, "echec"


# ------------------------------------------------------------------
# 3. Surface : texte -> nombre
# ------------------------------------------------------------------
def parse_surface(v):
    """Meme logique que parse_prix ; 'quatre-vingt' n'est PAS converti (non fiable)."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan, "absent"
    if isinstance(v, (int, float, np.integer, np.floating)):
        return float(v), "ok"
    s = sans_accent(v)
    if re.fullmatch(r"\d+(\.\d+)?", s):          # texte deja propre : simple lecture
        return float(s), "ok"
    s = re.sub(r"\s*(m2|m²)\s*$", "", s).replace(" ", "").replace(",", ".")
    try:
        return float(s), "corrige"
    except ValueError:
        return np.nan, "echec"


# ------------------------------------------------------------------
# 4. Dates : ISO ou JJ/MM/AAAA, sinon impossible
# ------------------------------------------------------------------
def parse_date(v):
    """Retourne (Timestamp ou NaT, etat). Les dates impossibles (32/13/2024) -> NaT."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return pd.NaT, "absent"
    s = str(v).strip()
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return pd.Timestamp(datetime.strptime(s, "%Y-%m-%d")), "ok"
        if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
            return pd.Timestamp(datetime.strptime(s, "%d/%m/%Y")), "corrige"
    except ValueError:
        return pd.NaT, "echec"     # format reconnu mais date impossible
    return pd.NaT, "echec"


# ------------------------------------------------------------------
# 5. Referentiels : categories, geographie
# ------------------------------------------------------------------
def charger_referentiels(dossier="referentiels"):
    cat = pd.read_csv(f"{dossier}/referentiel_categories.csv")
    geo = pd.read_csv(f"{dossier}/referentiel_geographique.csv")
    # synonyme (sans accent, minuscule) -> categorie officielle
    synonymes = {}
    for _, r in cat.iterrows():
        synonymes[sans_accent(r["categorie"])] = r["categorie"]
        for s in str(r["synonymes"]).split("|"):
            synonymes[sans_accent(s)] = r["categorie"]
    regions = {sans_accent(x): x for x in geo["region"].unique()}
    communes = {sans_accent(x): x for x in geo["ville"].unique()}
    paires = set(zip(geo["region"], geo["ville"]))
    return {"cat": cat.set_index("categorie"), "synonymes": synonymes,
            "regions": regions, "communes": communes, "paires": paires, "geo": geo}


def normaliser_categorie(v, ref):
    """'appart' / 'STUDIO' -> nom officiel. Retourne (valeur_ou_None, etat)."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None, "absent"
    cle = sans_accent(v)
    if cle in ref["synonymes"]:
        officiel = ref["synonymes"][cle]
        return officiel, ("ok" if str(v).strip() == officiel else "corrige")
    return None, "hors_referentiel"


def _normaliser_lieu(v, dictionnaire):
    """Region ou commune : casse/espaces, puis reparation du mojibake via le referentiel."""
    if v is None or (isinstance(v, float) and np.isnan(v)) or str(v).strip() == "":
        return None, "absent"
    cle = sans_accent(v)
    if cle in dictionnaire:
        officiel = dictionnaire[cle]
        return officiel, ("ok" if str(v) == officiel else "corrige")
    if FFFD in str(v):
        # le caractere perdu est inconnu : on cherche l'unique nom du referentiel
        # qui colle au motif ('lingu?re' -> 'linguere')
        motif = re.escape(cle).replace(re.escape(FFFD), ".")
        trouves = [off for k, off in dictionnaire.items() if re.fullmatch(motif, k)]
        if len(trouves) == 1:
            return trouves[0], "mojibake_repare"
        return None, "mojibake_ambigu"
    return None, "hors_referentiel"


def normaliser_region(v, ref):
    return _normaliser_lieu(v, ref["regions"])


def normaliser_commune(v, ref):
    return _normaliser_lieu(v, ref["communes"])


# ------------------------------------------------------------------
# 6. Statut : un seul vocabulaire
# ------------------------------------------------------------------
STATUTS = {"vendu": "Vendu", "vente conclue": "Vendu", "acte signe": "Vendu",
           "loue": "Loué", "en vente": "En vente", "disponible": "Disponible",
           "sous offre": "Sous offre", "retire": "Retiré", "a confirmer": "À confirmer"}


def normaliser_statut(v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    return STATUTS.get(sans_accent(v), None)


# ------------------------------------------------------------------
# 7. Standardisation : chaque source -> meme schema (SANS concatener encore)
# ------------------------------------------------------------------
COLONNES_STD = ["source", "id", "date", "type_transaction", "categorie", "region",
                "commune", "prix", "surface", "statut"]

# correspondance des noms de colonnes : nom standard <- nom dans la source
CARTE = {
    "agence":       dict(id="Code", date="Date", categorie="Type", region="Region",
                         commune="Ville", prix="Prix_FCFA", surface="Surface_m2", statut="Statut"),
    "historique":   dict(id="ID", date="DateVente", categorie="TypeBien", region="Region",
                         commune="Ville", prix="Prix", surface="Surface", statut=None),
    "notaires":     dict(id="id_acte", date="date_acte", categorie="type_bien", region="region",
                         commune="ville", prix="montant_fcfa", surface="superficie", statut="statut"),
    "particuliers": dict(id="annonce_id", date="annonce_date", categorie="annonce_details_type",
                         region="annonce_localisation_region", commune="annonce_localisation_ville",
                         prix="annonce_details_prix", surface="annonce_details_surface",
                         statut="annonce_statut", type_transaction="annonce_details_transaction"),
    "plateforme":   dict(id="ref_plateforme", date="date_mise_en_ligne", categorie="categorie",
                         region="region", commune="commune", prix="prix", surface="surface",
                         statut="statut", type_transaction="type_transaction"),
}
NOMS_SOURCES = {"Agence Teranga": "agence", "Historique": "historique", "Notaires": "notaires",
                "Particuliers": "particuliers", "Plateforme": "plateforme"}


def deduire_type_transaction(source, statut_brut, type_explicite):
    """Type de transaction : explicite si la source le donne, sinon deduit.
    - historique et notaires : ventes (date de vente / acte notarie)
    - agence : statut 'Loue'/'Disponible' = location (verifie sur les prix), sinon vente."""
    if type_explicite is not None and not pd.isna(type_explicite):
        return sans_accent(type_explicite), "explicite"
    if source in ("historique", "notaires"):
        return "vente", "deduit_source"
    s = sans_accent(statut_brut)
    return ("location" if s in ("loue", "disponible") else "vente"), "deduit_statut"


def standardiser(df, source, ref):
    """Transforme UNE source brute en tableau standard + traces des corrections."""
    c = CARTE[source]
    lignes = []
    for _, r in df.iterrows():
        get = lambda k: (r[c[k]] if c.get(k) else None)
        corr = []
        prix, e_prix = parse_prix(get("prix"))
        surf, e_surf = parse_surface(get("surface"))
        date, e_date = parse_date(get("date"))
        cat, e_cat = normaliser_categorie(get("categorie"), ref)
        reg, e_reg = normaliser_region(get("region"), ref)
        com, e_com = normaliser_commune(get("commune"), ref)
        ttr, e_ttr = deduire_type_transaction(source, get("statut"), get("type_transaction"))
        for champ, etat in [("prix", e_prix), ("surface", e_surf), ("date", e_date),
                            ("categorie", e_cat), ("region", e_reg), ("commune", e_com)]:
            if etat in ("corrige", "mojibake_repare"):
                corr.append(f"{champ}:{etat}")
        lignes.append({
            "source": source, "id": get("id"), "date": date, "type_transaction": ttr,
            "type_transaction_origine": e_ttr,
            "categorie": cat, "region": reg, "commune": com, "prix": prix, "surface": surf,
            "statut": normaliser_statut(get("statut")),
            # traces brutes + etats, pour justifier chaque decision
            "prix_brut": get("prix"), "surface_brut": get("surface"), "date_brut": get("date"),
            "categorie_brut": get("categorie"), "region_brut": get("region"),
            "commune_brut": get("commune"),
            "etat_prix": e_prix, "etat_surface": e_surf, "etat_date": e_date,
            "etat_categorie": e_cat, "etat_region": e_reg, "etat_commune": e_com,
            "corrections": ";".join(corr)})
    return pd.DataFrame(lignes)


# ------------------------------------------------------------------
# 8. Doublons
# ------------------------------------------------------------------
COLS_CONTENU = ["date", "type_transaction", "categorie", "region", "commune", "prix", "surface", "statut"]


def supprimer_doublons_id(df):
    """Meme (source, id) plusieurs fois.
    - contenu identique -> doublon exact : on garde une seule ligne
    - contenu different  -> on garde la 1re et on le signale (arbitrage trace)
    Retourne (df_sans_doublons, nb_exacts, nb_arbitres)."""
    df = df.copy()
    df["_contenu"] = df[COLS_CONTENU].astype(object).fillna("").astype(str).agg("|".join, axis=1)
    dup_id = df.duplicated(subset=["source", "id"], keep="first")
    meme_contenu = df.duplicated(subset=["source", "id", "_contenu"], keep="first")
    nb_exacts = int((dup_id & meme_contenu).sum())
    nb_arbitres = int((dup_id & ~meme_contenu).sum())
    df.loc[dup_id & ~meme_contenu, "corrections"] += ";id_duplique_arbitre"
    df = df[~dup_id].drop(columns="_contenu")
    return df, nb_exacts, nb_arbitres


def trouver_doublons_probables(df, tol_prix=0.20):
    """Doublon PROBABLE : meme commune + categorie + transaction + surface (arrondie 0.1),
    dans des sources differentes. 'Conflit' si les prix different de plus de tol_prix.
    On ne fusionne jamais : on signale seulement."""
    d = df.dropna(subset=["commune", "categorie", "surface", "prix"]).copy()
    d["_cle"] = (d["commune"] + "|" + d["categorie"] + "|" + d["type_transaction"]
                 + "|" + d["surface"].round(1).astype(str))
    prob, conflit = {}, {}
    for _, g in d.groupby("_cle"):
        if g["source"].nunique() > 1:
            ecart = (g["prix"].max() - g["prix"].min()) / g["prix"].max()
            for idx in g.index:
                prob[idx] = True
                conflit[idx] = bool(ecart > tol_prix)
    return prob, conflit


# ------------------------------------------------------------------
# 9. Classement : quarantaine / avertissement / propre
# ------------------------------------------------------------------
def classer(df, ref, date_ref=DATE_REFERENCE):
    """Applique les regles de regles_metier.md. Ajoute :
    raisons_quarantaine, avertissements, classe (quarantaine|avertissement|propre)."""
    df = df.copy().reset_index(drop=True)
    cat = ref["cat"]
    q = [[] for _ in range(len(df))]
    w = [[] for _ in range(len(df))]

    # --- regles BLOQUANTES (quarantaine) ---
    for i, r in df.iterrows():
        if pd.isna(r["id"]) or str(r["id"]).strip() == "":
            q[i].append("id_absent")
        if r["etat_prix"] == "absent":
            q[i].append("prix_absent")
        elif r["etat_prix"] == "echec":
            q[i].append("prix_non_numerique")
        elif r["prix"] <= 0:
            q[i].append("prix_nul_ou_negatif")
        if r["etat_surface"] == "absent":
            q[i].append("surface_absente")
        elif r["etat_surface"] == "echec":
            q[i].append("surface_non_numerique")
        elif r["surface"] <= 0:
            q[i].append("surface_nulle_ou_negative")
        if r["etat_date"] in ("absent", "echec"):
            q[i].append("date_impossible")
        elif r["date"] > date_ref and r["statut"] == "Vendu":
            q[i].append("date_future_et_vendu")

    ok = np.array([len(x) == 0 for x in q])
    prob, conflit = trouver_doublons_probables(df[ok])

    # --- AVERTISSEMENTS (conserver, signaler) ---
    for i, r in df.iterrows():
        if not ok[i]:
            continue
        vente = r["type_transaction"] == "vente"
        if r["surface"] < 5 or r["surface"] > 2000:
            w[i].append("surface_atypique_globale")
        if vente and (r["prix"] < 100_000 or r["prix"] > 2_000_000_000):
            w[i].append("prix_atypique_global")
        if vente and r["categorie"] in cat.index:          # fourchettes = prix de VENTE
            c = cat.loc[r["categorie"]]
            if r["prix"] < c["prix_min_indicatif"] or r["prix"] > c["prix_max_indicatif"]:
                w[i].append("prix_hors_fourchette_categorie")
        if r["categorie"] in cat.index:
            c = cat.loc[r["categorie"]]
            if r["surface"] < c["surface_min_typique"] or r["surface"] > c["surface_max_typique"]:
                w[i].append("surface_hors_typique_categorie")
        if r["categorie"] is None or pd.isna(r["categorie"]):
            w[i].append("categorie_hors_referentiel")
        if pd.isna(r["commune"]):
            w[i].append("commune_absente")
        elif pd.notna(r["region"]) and (r["region"], r["commune"]) not in ref["paires"]:
            w[i].append("region_commune_incoherentes")
        if r["date"] > date_ref:
            w[i].append("date_future")
        if "id_duplique_arbitre" in str(r["corrections"]):
            w[i].append("id_duplique_arbitre")
        if i in prob:
            w[i].append("doublon_probable_inter_sources")
        if conflit.get(i):
            w[i].append("conflit_prix_inter_sources")

    df["raisons_quarantaine"] = [";".join(x) for x in q]
    df["avertissements"] = [";".join(x) for x in w]
    df["classe"] = np.where(~ok, "quarantaine",
                    np.where(df["avertissements"] != "", "avertissement", "propre"))
    return df


def avertir_loyers_atypiques(df):
    """Les fourchettes du referentiel sont des prix de VENTE. Pour les loyers on confirme
    par l'IQR de log(prix) DANS chaque categorie (jamais l'IQR global)."""
    df = df.copy()
    loc = (df["type_transaction"] == "location") & (df["classe"] != "quarantaine")
    for cat, g in df[loc].groupby("categorie"):
        lp = np.log(g["prix"])
        q1, q3 = lp.quantile(.25), lp.quantile(.75)
        iqr = q3 - q1
        hors = g.index[(lp < q1 - 1.5 * iqr) | (lp > q3 + 1.5 * iqr)]
        for i in hors:
            df.loc[i, "avertissements"] = ";".join(filter(None, [df.loc[i, "avertissements"], "loyer_hors_iqr_categorie"]))
            df.loc[i, "classe"] = "avertissement"
    return df
