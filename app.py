# Importation des librairies 
import pandas as pd 
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# Création de la fonction nettoyage pour nettoyer les csv
def nettoyage(csv):
    Dataframe = pd.read_csv(csv, sep=',')
    Dataframe['Date'] = pd.to_datetime(Dataframe['Date'], format='%Y-%m-%d')
    Dataframe.sort_values(by='Date', ascending=True)
    Dataframe.drop_duplicates(keep='first')
    Dataframe = Dataframe[['Date','Cours Ajuste']].rename(columns={'Cours Ajuste':csv.split(' ')[0]})
    return Dataframe
@st.cache_data
def charger_et_traiter_donnees():
# Application de la fonction nettoyage
    listes_csv = ['BOAC jul 24-jul 26.csv', 'CIEC jul 24-jul 26.csv', 'ECOC jul 24-jul 26.csv', 
    'ONTBF jul 24-jul 26.csv', 'PALC jul 24-jul 26.csv', 'SGBC jul 24-jul 26.csv', 
    'SICC jul 24-jul 26.csv', 'SNTS jul 24-jul 26.csv', 'TTLC jul 24-jul 26.csv']
    liste_vide = []
    for action in listes_csv:
        df_nettoyé = nettoyage(action)
        liste_vide.append(df_nettoyé.set_index('Date'))
    Dataframe_final = pd.concat(liste_vide, axis=1)
    print(Dataframe_final.shape)

# substitution nan dans SICC par valeur d'avant
    Dataframe_final['SICC'] = Dataframe_final['SICC'].ffill()
    Dataframe_variations = Dataframe_final.pct_change()
    Dataframe_variations_trans = Dataframe_variations.dropna(axis=0)

# Calcul rendements annualisés, matrice cov ann, rendement,varaince, volatilité du port
    liste_actions = ['BOAC','CIEC','ECOC','ONTBF','PALC','SGBC','SICC','SNTS','TTLC']
    rendement_annualisé = []
    for nom in liste_actions:
        DF = Dataframe_variations_trans[nom]
        calcul = DF.mean()*252
        rendement_annualisé.append(calcul)
    print(rendement_annualisé)

    matrice_cov = Dataframe_variations_trans[['BOAC','CIEC','ECOC','ONTBF','PALC','SGBC',
    'SICC','SNTS','TTLC']].cov()
    matrice_cov_annualisé = 252 * matrice_cov
    return liste_actions, rendement_annualisé, matrice_cov_annualisé
liste_actions, rendement_annualisé, matrice_cov_annualisé = charger_et_traiter_donnees()

st.sidebar.markdown("---")
st.sidebar.header("Sélection des Actions")

# 1. Widget de sélection multiple des actions
actions_selectionnees = st.sidebar.multiselect(
    label="Choisissez les actions à inclure :",
    options=liste_actions,
    default=liste_actions  # Par défaut, toutes les actions sont sélectionnées
)

# 2. Vérification : l'utilisateur doit choisir au moins 2 actions
if len(actions_selectionnees) < 2:
    st.warning("Veuillez sélectionner au moins **2 actions** pour constituer un portefeuille.")
    st.stop()  # Stoppe le code ici tant qu'il n'y a pas au moins 2 actions


# Slider interactif 
st.sidebar.header("Paramètre de simulation")
nbres_simulations = st.sidebar.slider(
    label = "Nombres de simulations Monte Carlo",
    min_value = 1000,
    max_value = 20000,
    value = 10000,
    step = 1000
)
st.sidebar.markdown("---")
st.sidebar.info(f"Nombres d'actifs dans le portefeuille : {len(actions_selectionnees)}")

# Simulation de 10000 portefeuilles aléatoires
rendements = []
volatilités = []
poids = []
matrice_rendement = np.array(rendement_annualisé)

# Filtrer les rendements
indices_selection = [liste_actions.index(a) for a in actions_selectionnees]
rendement_filtre = np.array(rendement_annualisé)[indices_selection]
# Filtrer la matrice de covariance
matrice_cov_filtree = matrice_cov_annualisé.loc[actions_selectionnees, actions_selectionnees].values
for element in range(nbres_simulations):
    port = np.random.rand(len(actions_selectionnees))
    normalisation = port/port.sum()
    poids.append(normalisation)
    rendement_estimé = np.dot(normalisation, rendement_filtre)
    rendements.append(rendement_estimé)
    var_port = np.dot(normalisation, np.dot(matrice_cov_filtree, normalisation))
    volatilité = np.sqrt(var_port)
    volatilités.append(volatilité)
print(len(rendements))
print(len(poids))
print(len(volatilités))
print(max(rendements))
print(min(rendements))
print(max(volatilités))
print(min(volatilités))

# Ratio de sharpe : meilleur poids selon rendement/risque
rendements_trans = np.array(rendements)
volatilités_trans = np.array(volatilités)
calculs = rendements_trans/volatilités_trans
meilleur_index = calculs.argmax()
le_max = calculs.max()

for index,action in enumerate(actions_selectionnees):
   print(f"{action} : {poids[meilleur_index][index]:.2%}")

# Graphique frontière efficiente
plt.scatter(volatilités, rendements)
plt.scatter(volatilités[meilleur_index], rendements[meilleur_index], s=100, color='red')
plt.xlabel('Volatilité')
plt.ylabel('Rendement espéré')
plt.title('Frontière efficiente - Portefeuilles simulés (Monte Carlo)')
plt.show()

st.title("BRVM Portfolio Optimizer")
col1, col2, col3 = st.columns(3)
with col1 : 
    st.metric(label = "Rendement espéré du portefeuille", value = f"{rendements[meilleur_index]:.2%}")
with col2:
    st.metric(label = "volatilité(risque) du portefeuille", value = f"{volatilités[meilleur_index]:.2%}")
with col3 : 
    st.metric(label = "Ratio de sharpe", value = f"{le_max:.2f}" )

st.markdown("---")
st.subheader("Allocation du portefeuille optimal")
# 2. Création du DataFrame d'allocation pour Streamlit
df_allocation = pd.DataFrame({
    'Actions': actions_selectionnees,
    'Pondération (%)': [round(poids[meilleur_index][i] * 100, 2) for i in range(len(actions_selectionnees))]
}).sort_values(by='Pondération (%)', ascending=False)

# 3. Affichage dans Streamlit
st.dataframe(df_allocation, hide_index=True)

# Convertir le DataFrame en CSV
csv_data = df_allocation.to_csv(index=False).encode('utf-8')

# Créer le bouton de téléchargement
st.download_button(
    label="Télécharger l'allocation (CSV)",
    data=csv_data,
    file_name='allocation_portefeuille_optimal.csv',
    mime='text/csv')

st.markdown("---")
st.subheader("Frontière Efficiente (Simulation monte carlo)")
fig, ax = plt.subplots(figsize=(10,6))
ax.scatter(volatilités, rendements, c=calculs, cmap='viridis', alpha=0.4, s=15)
ax.scatter(volatilités[meilleur_index], rendements[meilleur_index], color='red',s=150,marker='*', label='Portefeuille Optimal (Max sharpe)')
ax.set_xlabel('Volatilité (Risque)')
ax.set_ylabel('Rendement Espéré')
ax.set_title('Frontière Efficiente & Portefeuilles Simulés')
ax.legend()
ax.grid(True, linestyle='--', alpha=0.5)
st.pyplot(fig)