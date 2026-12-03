# Rapport qualité — ImmoAnalyse

*Généré automatiquement par le notebook. Date de référence pour les « dates futures » : 2026-01-15 (Date_export de la feuille Params d'agence).*

## Bilan global
- Lignes brutes : **3184** (5 sources) → après suppression de 15 doublons exacts : **3169**
- **2874** conformes (90.7 %) · **109** avec avertissement · **186** en quarantaine (5.9 %)
- Chaque ligne est dans exactement un fichier : `donnees_propres.csv`, `avertissements.csv`, `quarantine.csv`.

## Mesure 1 — Taux de valeurs manquantes par colonne (état initial, %)
| source | date (%) | type_transaction (%) | statut (%) | commune (%) | prix (%) | surface (%) |
|---|---|---|---|---|---|---|
| agence | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| historique | 0.0 | 0.0 | 100.0 | 1.5 | 1.9 | 0.0 |
| notaires | 1.5 | 0.0 | 0.0 | 0.0 | 3.4 | 0.0 |
| particuliers | 0.0 | 0.0 | 0.0 | 0.0 | 8.6 | 10.8 |
| plateforme | 0.0 | 0.0 | 0.0 | 0.0 | 0.7 | 0.6 |

**Mécanisme des manquants, par source** (structurel = colonne absente ; aléatoire = quelques lignes) :

| source | champ | % manquant | mécanisme |
|---|---|---|---|
| historique | statut | 100.0 | STRUCTUREL (colonne absente de la source) |
| historique | commune | 1.5 | ALÉATOIRE (quelques lignes) |
| historique | prix | 1.9 | ALÉATOIRE (quelques lignes) |
| notaires | date | 1.5 | ALÉATOIRE (quelques lignes) |
| notaires | prix | 3.4 | ALÉATOIRE (quelques lignes) |
| particuliers | prix | 8.6 | ALÉATOIRE (quelques lignes) |
| particuliers | surface | 10.8 | ALÉATOIRE (quelques lignes) |
| plateforme | prix | 0.7 | ALÉATOIRE (quelques lignes) |
| plateforme | surface | 0.6 | ALÉATOIRE (quelques lignes) |

## Mesure 2 — Nombre de doublons exacts (qualité de la source)
| source | doublons exacts (toutes colonnes) | ids dupliqués | supprimés (contenu identique) |
|---|---|---|---|
| agence | 0 | 0 | 0 |
| historique | 0 | 0 | 0 |
| notaires | 0 | 0 | 0 |
| particuliers | 0 | 0 | 0 |
| plateforme | 15 | 15 | 15 |

## Mesure 3 — Nombre de doublons probables (risque de fuite entre sources)
| mesure | valeur |
|---|---|
| lignes en doublon probable | 12 |
| groupes de doublons probables | 6 |
| dont en conflit de prix (> 20 %) | 6 |
| fusionnés | 0 |

## Mesure 4 — Nombre d'erreurs de conversion par champ (qualité du parsing)
| source | champ | convertis (texte->nombre/date) | échecs | NaN créés |
|---|---|---|---|---|
| agence | prix | 0 | 0 | 0 |
| agence | surface | 0 | 0 | 0 |
| agence | date | 298 | 0 | 0 |
| historique | prix | 72 | 0 | 0 |
| historique | surface | 50 | 0 | 0 |
| historique | date | 215 | 0 | 0 |
| notaires | prix | 0 | 0 | 0 |
| notaires | surface | 0 | 0 | 0 |
| notaires | date | 0 | 6 | 6 |
| particuliers | prix | 5 | 2 | 2 |
| particuliers | surface | 0 | 4 | 4 |
| particuliers | date | 446 | 0 | 0 |
| plateforme | prix | 65 | 6 | 6 |
| plateforme | surface | 29 | 0 | 0 |
| plateforme | date | 0 | 0 | 0 |

## Mesure 5 — Enregistrements corrigés / mis en quarantaine / conservés avec avertissement
| source | lignes | corrigées | quarantaine | avertissements | conformes |
|---|---|---|---|---|---|
| agence | 640 | 304 | 9 | 22 | 609 |
| historique | 528 | 425 | 10 | 19 | 499 |
| notaires | 410 | 0 | 20 | 17 | 373 |
| particuliers | 731 | 449 | 136 | 24 | 571 |
| plateforme | 860 | 96 | 11 | 27 | 822 |
| TOTAL | 3169 | 1274 | 186 | 109 | 2874 |

## Mesure 6 — Taux d'enregistrements entièrement conformes (santé globale)
| mesure | valeur |
|---|---|
| lignes entièrement conformes (donnees_propres) | 90.7 % |
| lignes conservées (propres + avertissements) | 94.1 % |
| lignes en quarantaine | 5.9 % |

Par source :

| source | % conformes |
|---|---|
| agence | 95.2 |
| historique | 94.5 |
| notaires | 91.0 |
| particuliers | 78.1 |
| plateforme | 95.6 |

## Détail des raisons de quarantaine
| index | lignes |
|---|---|
| prix_absent | 85 |
| surface_absente | 80 |
| prix_non_numerique | 7 |
| date_impossible | 6 |
| prix_nul_ou_negatif | 5 |
| surface_nulle_ou_negative | 4 |
| surface_non_numerique | 4 |
| date_future_et_vendu | 1 |

## Détail des avertissements
| index | lignes |
|---|---|
| prix_hors_fourchette_categorie | 80 |
| doublon_probable_inter_sources | 12 |
| commune_absente | 8 |
| conflit_prix_inter_sources | 6 |
| region_commune_incoherentes | 4 |
| date_future | 4 |
| surface_hors_typique_categorie | 3 |

## Corrections appliquées (traçabilité)
| index | lignes |
|---|---|
| date:corrige | 959 |
| categorie:corrige | 157 |
| prix:corrige | 141 |
| commune:mojibake_repare | 141 |
| region:mojibake_repare | 118 |
| surface:corrige | 79 |
| commune:corrige | 12 |

## Limites reconnues
- Le fichier `agence` contient 640 lignes alors que la fiche de conception en annonce 680 (on travaille avec ce qu'on a).
- `particuliers` perd 136 lignes sur 731 (18.6 %) à cause de prix/surface absents : source sous-représentée.
- Le type de transaction d'`agence` est déduit du statut (Loué/Disponible = location) : hypothèse vérifiée sur les prix, non prouvée.
- Les doublons probables sont signalés mais non fusionnés (aucune adresse pour le prouver).
