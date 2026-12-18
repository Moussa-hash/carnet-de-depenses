# ============================================================
# PROJET : CARNET DE DEPENSES
# Application de gestion des depenses avec Streamlit
# Lancement : python -m streamlit run main.py
# ============================================================

import json
import csv
import io
from pathlib import Path
from datetime import date, datetime

import streamlit as st
import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Carnet de dépenses",
    layout="wide",
    initial_sidebar_state="expanded"
)

DOSSIER = Path(__file__).resolve().parent / "donnees"
FICHIER_JSON = DOSSIER / "depenses.json"

CATEGORIES = [
    "Alimentation",
    "Logement",
    "Santé",
    "Sport",
    "Transport",
    "Autres"
]


# ============================================================
# 2. DESIGN PROFESSIONNEL
# ============================================================

st.markdown("""
<style>

/* Fond général */
.stApp {
    background-color: #F4F6FA;
    color: #202B3C;
    font-family: Arial, sans-serif;
}

/* Zone principale */
.block-container {
    padding-top: 2.2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* Barre latérale */
section[data-testid="stSidebar"] {
    background-color: #17243A;
    border-right: 1px solid #263750;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

section[data-testid="stSidebar"] label {
    color: #DCE4EF !important;
}

/* Titres */
h1 {
    color: #17243A !important;
    font-size: 30px !important;
    font-weight: 700 !important;
}

h2, h3 {
    color: #17243A !important;
    font-weight: 650 !important;
}

/* Paragraphes */
p {
    color: #64748B;
}

/* Cartes des indicateurs */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E3E8F0;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(20, 40, 70, 0.04);
}

div[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: 14px;
}

div[data-testid="stMetricValue"] {
    color: #17243A !important;
    font-size: 27px;
    font-weight: 700;
}

/* Boutons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #244A78;
    color: white;
    border: none;
    border-radius: 7px;
    padding: 9px 20px;
    font-weight: 600;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #18395F;
    color: white;
    border: none;
}

/* Champs de saisie */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    border-radius: 7px;
}

/* Tableaux */
div[data-testid="stDataFrame"] {
    border: 1px solid #E3E8F0;
    border-radius: 9px;
}

/* Séparateurs */
hr {
    border-color: #E1E7EF;
}

/* Petit texte de présentation */
.entete-secondaire {
    color: #718096;
    font-size: 14px;
    margin-top: -12px;
    margin-bottom: 25px;
}

/* En-tête de navigation */
.navigation-titre {
    color: #FFFFFF;
    font-size: 22px;
    font-weight: 700;
    padding: 15px 0 5px 0;
}

.navigation-description {
    color: #AAB9CC;
    font-size: 12px;
    margin-bottom: 25px;
}

/* Pied de page */
.pied-page {
    text-align: center;
    color: #94A3B8;
    font-size: 12px;
    padding-top: 15px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. GESTION DES DONNEES
# ============================================================

def depense_valide(depense):

    if not isinstance(depense, dict):
        return False

    cles = ["libelle", "categorie", "montant", "date"]

    for cle in cles:
        if cle not in depense:
            return False

    montant = depense["montant"]

    if isinstance(montant, bool):
        return False

    if not isinstance(montant, (int, float)):
        return False

    if not 0 < montant < 1000000:
        return False

    if depense["categorie"] not in CATEGORIES:
        return False

    if not isinstance(depense["libelle"], str):
        return False

    if not depense["libelle"].strip():
        return False

    if not isinstance(depense["date"], str):
        return False

    try:
        datetime.strptime(depense["date"], "%d/%m/%Y")
    except ValueError:
        return False

    return True


def charger_json():

    if not FICHIER_JSON.exists():
        return []

    try:
        with open(FICHIER_JSON, "r", encoding="utf-8") as fichier:
            contenu = json.load(fichier)

    except (json.JSONDecodeError, OSError):
        st.error("Impossible de lire le fichier de sauvegarde.")
        return []

    if not isinstance(contenu, list):
        st.error("Le fichier JSON est invalide.")
        return []

    carnet = []

    for depense in contenu:

        # Compatibilité avec l'ancienne catégorie
        if isinstance(depense, dict):
            if depense.get("categorie") == "Alimentations":
                depense["categorie"] = "Alimentation"

        if depense_valide(depense):
            carnet.append(depense)

    return carnet


def sauvegarder_json(carnet):

    try:
        DOSSIER.mkdir(parents=True, exist_ok=True)

        with open(FICHIER_JSON, "w", encoding="utf-8") as fichier:
            json.dump(
                carnet,
                fichier,
                indent=4,
                ensure_ascii=False
            )

        return True

    except OSError:
        st.error("Erreur lors de la sauvegarde des données.")
        return False


# ============================================================
# 4. FONCTIONS DE GESTION
# ============================================================

def ajouter_depense(libelle, categorie, montant, date_depense):

    depense = {
        "libelle": libelle,
        "categorie": categorie,
        "montant": montant,
        "date": date_depense.strftime("%d/%m/%Y")
    }

    depenses.append(depense)

    return sauvegarder_json(depenses)


def supprimer_depense(numero):

    depenses.pop(numero)

    return sauvegarder_json(depenses)


def calcul_total(carnet):

    total = 0

    for depense in carnet:
        total += depense["montant"]

    return total


def calcul_moyenne(carnet):

    if len(carnet) == 0:
        return 0

    return calcul_total(carnet) / len(carnet)


def repartition_par_categorie(carnet):

    repartition = {}

    for categorie in CATEGORIES:

        somme = 0

        for depense in carnet:

            if depense["categorie"] == categorie:
                somme += depense["montant"]

        repartition[categorie] = somme

    return repartition


def exporter_csv(carnet):

    sortie = io.StringIO()

    champs = ["libelle", "categorie", "montant", "date"]

    ecrivain = csv.DictWriter(
        sortie,
        fieldnames=champs,
        delimiter=";"
    )

    ecrivain.writeheader()
    ecrivain.writerows(carnet)

    return sortie.getvalue().encode("utf-8-sig")


# ============================================================
# 5. CHARGEMENT DES DEPENSES
# ============================================================

depenses = charger_json()


# ============================================================
# 6. NAVIGATION
# ============================================================

st.sidebar.markdown(
    '<div class="navigation-titre">GESTION FINANCIERE</div>',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div class="navigation-description">'
    'Carnet personnel de dépenses'
    '</div>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Tableau de bord",
        "Ajouter une dépense",
        "Liste des dépenses",
        "Statistiques",
        "Filtrer par catégorie",
        "Supprimer une dépense",
        "Exporter les données"
    ],
    label_visibility="visible"
)

st.sidebar.divider()

st.sidebar.caption(
    f"{len(depenses)} dépense(s) enregistrée(s)"
)


# ============================================================
# 7. TABLEAU DE BORD
# ============================================================

if page == "Tableau de bord":

    st.title("Tableau de bord")

    st.markdown(
        '<div class="entete-secondaire">'
        'Vue générale de votre situation financière et de vos dépenses.'
        '</div>',
        unsafe_allow_html=True
    )

    total = calcul_total(depenses)
    moyenne = calcul_moyenne(depenses)
    nombre = len(depenses)

    # Calcul des dépenses du mois actuel
    total_mois = 0

    for depense in depenses:

        date_depense = datetime.strptime(
            depense["date"], "%d/%m/%Y"
        ).date()

        if (
            date_depense.month == date.today().month
            and date_depense.year == date.today().year
        ):
            total_mois += depense["montant"]

    # Indicateurs financiers
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total des dépenses",
        f"{total:,.2f} €".replace(",", " ")
    )

    col2.metric(
        "Dépenses ce mois",
        f"{total_mois:,.2f} €".replace(",", " ")
    )

    col3.metric(
        "Nombre de dépenses",
        nombre
    )

    col4.metric(
        "Dépense moyenne",
        f"{moyenne:,.2f} €".replace(",", " ")
    )

    st.divider()

    col_gauche, col_droite = st.columns([1.5, 1])

    with col_gauche:

        st.subheader("Dernières dépenses")

        if not depenses:

            st.info("Aucune dépense enregistrée.")

        else:

            dernieres = depenses[-5:][::-1]

            tableau = pd.DataFrame(dernieres)

            tableau = tableau.rename(columns={
                "libelle": "Libellé",
                "categorie": "Catégorie",
                "montant": "Montant (€)",
                "date": "Date"
            })

            tableau["Montant (€)"] = tableau["Montant (€)"].map(
                lambda x: f"{x:.2f} €"
            )

            st.dataframe(
                tableau,
                use_container_width=True,
                hide_index=True
            )

    with col_droite:

        st.subheader("Répartition par catégorie")

        if depenses:

            repartition = repartition_par_categorie(depenses)

            donnees = pd.DataFrame({
                "Catégorie": list(repartition.keys()),
                "Montant": list(repartition.values())
            })

            donnees = donnees[donnees["Montant"] > 0]

            if not donnees.empty:

                st.bar_chart(
                    donnees,
                    x="Catégorie",
                    y="Montant",
                    horizontal=True
                )

            else:
                st.info("Aucune donnée disponible.")

        else:
            st.info("Ajoutez des dépenses pour afficher le graphique.")


# ============================================================
# 8. AJOUTER UNE DEPENSE
# ============================================================

elif page == "Ajouter une dépense":

    st.title("Ajouter une dépense")

    st.markdown(
        '<div class="entete-secondaire">'
        'Enregistrez une nouvelle opération dans votre carnet.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("formulaire_depense"):

        col1, col2 = st.columns(2)

        with col1:

            libelle = st.text_input(
                "Libellé de la dépense",
                placeholder="Exemple : Courses alimentaires"
            )

            categorie = st.selectbox(
                "Catégorie",
                CATEGORIES
            )

        with col2:

            montant = st.number_input(
                "Montant en euros",
                min_value=0.01,
                max_value=999999.99,
                value=10.0,
                step=0.50
            )

            date_depense = st.date_input(
                "Date de la dépense",
                value=date.today(),
                max_value=date.today(),
                format="DD/MM/YYYY"
            )

        bouton = st.form_submit_button(
            "Enregistrer la dépense",
            use_container_width=True
        )

        if bouton:

            if not libelle.strip():

                st.error("Le libellé ne peut pas être vide.")

            else:

                resultat = ajouter_depense(
                    libelle.strip(),
                    categorie,
                    montant,
                    date_depense
                )

                if resultat:
                    st.success("La dépense a été enregistrée.")
                    st.rerun()


# ============================================================
# 9. LISTE DES DEPENSES
# ============================================================

elif page == "Liste des dépenses":

    st.title("Liste des dépenses")

    st.markdown(
        '<div class="entete-secondaire">'
        'Consultez toutes les opérations enregistrées.'
        '</div>',
        unsafe_allow_html=True
    )

    if not depenses:

        st.info("Aucune dépense enregistrée.")

    else:

        tableau = pd.DataFrame(depenses)

        tableau = tableau.rename(columns={
            "libelle": "Libellé",
            "categorie": "Catégorie",
            "montant": "Montant (€)",
            "date": "Date"
        })

        st.dataframe(
            tableau,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Montant (€)": st.column_config.NumberColumn(
                    "Montant (€)",
                    format="%.2f €"
                )
            }
        )

        st.caption(
            f"Total : {len(depenses)} dépense(s)"
        )


# ============================================================
# 10. STATISTIQUES
# ============================================================

elif page == "Statistiques":

    st.title("Statistiques")

    st.markdown(
        '<div class="entete-secondaire">'
        'Analysez vos dépenses et leur répartition.'
        '</div>',
        unsafe_allow_html=True
    )

    if not depenses:

        st.info("Ajoutez des dépenses pour consulter les statistiques.")

    else:

        total = calcul_total(depenses)
        moyenne = calcul_moyenne(depenses)

        col1, col2 = st.columns(2)

        col1.metric("Total dépensé", f"{total:.2f} €")
        col2.metric("Dépense moyenne", f"{moyenne:.2f} €")

        st.divider()

        st.subheader("Répartition par catégorie")

        repartition = repartition_par_categorie(depenses)

        donnees = pd.DataFrame({
            "Catégorie": list(repartition.keys()),
            "Montant": list(repartition.values())
        })

        donnees = donnees[donnees["Montant"] > 0]

        if not donnees.empty:

            st.bar_chart(
                donnees,
                x="Catégorie",
                y="Montant",
                horizontal=True
            )

            st.subheader("Détail des catégories")

            for categorie, somme in repartition.items():

                if somme > 0:

                    pourcentage = somme / total * 100

                    st.write(
                        f"**{categorie}** : "
                        f"{somme:.2f} € — {pourcentage:.1f} %"
                    )


# ============================================================
# 11. FILTRER PAR CATEGORIE
# ============================================================

elif page == "Filtrer par catégorie":

    st.title("Filtrer les dépenses")

    st.markdown(
        '<div class="entete-secondaire">'
        'Affichez les dépenses correspondant à une catégorie.'
        '</div>',
        unsafe_allow_html=True
    )

    categorie_choisie = st.selectbox(
        "Sélectionnez une catégorie",
        CATEGORIES
    )

    depenses_filtrees = [
        depense
        for depense in depenses
        if depense["categorie"] == categorie_choisie
    ]

    if not depenses_filtrees:

        st.info("Aucune dépense dans cette catégorie.")

    else:

        total = calcul_total(depenses_filtrees)

        st.metric(
            f"Total - {categorie_choisie}",
            f"{total:.2f} €"
        )

        tableau = pd.DataFrame(depenses_filtrees)

        tableau = tableau.rename(columns={
            "libelle": "Libellé",
            "categorie": "Catégorie",
            "montant": "Montant (€)",
            "date": "Date"
        })

        st.dataframe(
            tableau,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 12. SUPPRIMER UNE DEPENSE
# ============================================================

elif page == "Supprimer une dépense":

    st.title("Supprimer une dépense")

    st.markdown(
        '<div class="entete-secondaire">'
        'Sélectionnez une opération à supprimer.'
        '</div>',
        unsafe_allow_html=True
    )

    if not depenses:

        st.info("Aucune dépense à supprimer.")

    else:

        numeros = list(range(len(depenses)))

        numero_choisi = st.selectbox(
            "Sélectionnez la dépense",
            numeros,
            format_func=lambda i: (
                f"{depenses[i]['date']} | "
                f"{depenses[i]['libelle']} | "
                f"{depenses[i]['montant']:.2f} €"
            )
        )

        st.warning(
            "La suppression est définitive. "
            "Vérifiez votre sélection avant de continuer."
        )

        confirmer = st.checkbox(
            "Je confirme la suppression de cette dépense."
        )

        if st.button("Supprimer la dépense", type="primary"):

            if confirmer:

                resultat = supprimer_depense(numero_choisi)

                if resultat:
                    st.success("La dépense a été supprimée.")
                    st.rerun()

            else:

                st.error("Veuillez confirmer la suppression.")


# ============================================================
# 13. EXPORTER LES DONNEES
# ============================================================

elif page == "Exporter les données":

    st.title("Exporter les données")

    st.markdown(
        '<div class="entete-secondaire">'
        'Téléchargez vos données pour les exploiter dans Excel.'
        '</div>',
        unsafe_allow_html=True
    )

    if not depenses:

        st.info("Aucune donnée à exporter.")

    else:

        st.metric(
            "Dépenses disponibles",
            len(depenses)
        )

        fichier_csv = exporter_csv(depenses)

        st.download_button(
            label="Télécharger le fichier CSV",
            data=fichier_csv,
            file_name="depenses.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.caption(
            "Format CSV compatible avec Microsoft Excel."
        )


# ============================================================
# 14. PIED DE PAGE
# ============================================================

st.divider()

st.markdown(
    '<div class="pied-page">'
    'Carnet de dépenses | Application développée avec Python et Streamlit'
    '</div>',
    unsafe_allow_html=True
)
