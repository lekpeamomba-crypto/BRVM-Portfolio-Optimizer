# BRVM Portfolio Optimizer

Application interactive d'optimisation de portefeuille (théorie moderne du portefeuille de Markowitz) appliquée à un échantillon de 9 valeurs cotées à la BRVM (Bourse Régionale des Valeurs Mobilières, zone UEMOA).

 **Démo Streamlit** : https://brvm-portfolio-optimizer-6mcsugtnquaekdaw3es85w.streamlit.app/

---

## Aperçu

Ce projet applique la théorie moderne du portefeuille (Markowitz, 1952) à un échantillon de 9 actions du marché BRVM, avec simulation Monte Carlo pour approximer la frontière efficiente et identifier une allocation optimale rendement/risque.

**Actions incluses** : BOAC, CIEC, ECOC, ONTBF, PALC, SGBC, SICC, SNTS, TTLC

> **Scope** : ce projet porte sur un échantillon de 9 valeurs choisies, pas sur l'ensemble du marché BRVM (~45 sociétés cotées).

---

## Méthodologie

### Données
- Cours ajustés quotidiens, période juillet 2024 – juillet 2026
- Nettoyage : parsing des dates, suppression des doublons, gestion des valeurs manquantes

### Traitement du cas SICC
SICC disposait de significativement moins de lignes de données que les 8 autres tickers. Choix retenu : **outer join + forward-fill (ffill)** plutôt qu'un inner join, afin de préserver l'historique complet des 8 autres titres. Limite connue : les valeurs "comblées" par ffill sur SICC ne reflètent pas de vrais cours de marché sur ces jours-là.

### Rendements
Rendements **arithmétiques** (`pct_change()`), conformément à la formulation originale de Markowitz (1952), qui travaille en rendements arithmétiques plutôt qu'en log-rendements.

### Recherche du ratio optimal par simulation
- Matrice de covariance annualisée (×252 jours de bourse)
- **Simulation Monte Carlo** (10 000 portefeuilles à poids aléatoires normalisés) pour visualiser la frontière efficiente

---

## Limites connues

- **Optimum approché, pas exact** : l'allocation "optimale" affichée est le meilleur point trouvé parmi 10 000 simulations Monte Carlo, pas la solution analytique exacte (qui nécessiterait `scipy.optimize` avec descente de gradient sous contraintes). L'écart avec le véritable optimum est généralement faible mais non nul.
- **Échantillon limité** : 9 titres sur ~45 cotés à la BRVM — pas représentatif de l'ensemble du marché.
- **Pas de vente à découvert** : les poids sont contraints entre 0% et 100% (portefeuille long-only).
- **Ratio de Sharpe** calculé sans soustraction du taux sans risque : `(rendement - taux_sans_risque) / volatilité`
- **SICC comblé par ffill** : voir section ci-dessus.

---

## Stack technique

- Python (pandas, numpy)
- Matplotlib (visualisation frontière efficiente)
- Streamlit (application interactive)

---

## Utilisation

```bash
pip install -r requirements.txt
streamlit run app.py
```

Dans l'application :
1. Sélectionnez les actions à inclure dans le portefeuille
2. Ajustez le nombre de simulations Monte Carlo
3. Consultez le rendement espéré, la volatilité et le ratio de Sharpe du portefeuille optimal
4. Visualisez l'allocation recommandée par action

---

## Prochaines étapes

- [ ] Intégration de `scipy.optimize` (SLSQP) pour l'optimum exact, en complément du nuage Monte Carlo
- [ ] Taux sans risque paramétrable dans l'interface (actuellement fixé manuellement)
- [ ] Backtesting de l'allocation optimale sur données historiques

---

## Auteur

Lekpea Momba Richmond Arthur — Étudiant en Master banque Finance (Marchés Financiers et Finance d'Entreprise), CESAG Dakar. Stagiaire en risque de marché & ALM chez Orabank Côte d'Ivoire.
