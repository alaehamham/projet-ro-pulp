
import streamlit as st
import pulp

st.set_page_config(
    page_title="Résolution des PL",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Résolution des problèmes de programmation linéaire")

st.markdown("""
Bienvenue dans notre application de recherche opérationnelle !

Cette application permet de résoudre des problèmes de
programmation linéaire grâce à la bibliothèque PuLP.
""")

st.divider()

st.subheader("1. Fonction objectif")

direction = st.selectbox(
    "Choisir le type d'optimisation",
    ["Maximisation", "Minimisation"]
)

n = st.number_input(
    "Nombre de variables",
    min_value=1,
    max_value=10,
    value=2
)

variables = [f"x{i+1}" for i in range(int(n))]

coefficients = {}

cols = st.columns(int(n))

for i, var in enumerate(variables):
    with cols[i]:
        coefficients[var] = st.number_input(
            f"Coefficient de {var}",
            value=3.0 if i == 0 else 5.0,
            key=f"obj_{var}"
        )

st.divider()
st.subheader("2. Contraintes")

m = st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=20,
    value=3
)

constraints = []

for i in range(int(m)):

    st.write(f"Contrainte {i+1}")

    cols = st.columns([2] * int(n) + [1, 1])

    row = {}

    for j, var in enumerate(variables):
        with cols[j]:
            row[var] = st.number_input(
                f"Coefficient {var}",
                value=1.0,
                key=f"c_{i}_{var}"
            )

    with cols[int(n)]:
        sign = st.selectbox(
            "Signe",
            ["<=", ">=", "="],
            key=f"sign_{i}"
        )

    with cols[int(n)+1]:
        rhs = st.number_input(
            "Second membre",
            value=[4.0, 12.0, 18.0][i]
            if i < 3 else 10.0,
            key=f"rhs_{i}"
        )

    constraints.append((row, sign, rhs))

st.divider()

if st.button("🚀 Résoudre le problème", type="primary"):

    sense = (
        pulp.LpMaximize
        if direction == "Maximisation"
        else pulp.LpMinimize
    )

    model = pulp.LpProblem("Probleme_PL", sense)

    x = {
        var: pulp.LpVariable(
            var,
            lowBound=0,
            cat="Continuous"
        )
        for var in variables
    }

    model += pulp.lpSum(
        coefficients[var] * x[var]
        for var in variables
    )

    for i, (row, sign, rhs) in enumerate(constraints):

        expression = pulp.lpSum(
            row[var] * x[var]
            for var in variables
        )

        if sign == "<=":
            model += expression <= rhs
        elif sign == ">=":
            model += expression >= rhs
        else:
            model += expression == rhs

    solver = pulp.PULP_CBC_CMD(msg=False)
    model.solve(solver)

    status = pulp.LpStatus[model.status]

    st.subheader("3. Résultats")

    if status == "Optimal":

        st.success("Solution optimale trouvée !")

        st.metric(
            "Valeur optimale de Z",
            f"{pulp.value(model.objective):.4f}"
        )

        st.write("Valeurs des variables :")

        for var in variables:
            st.write(
                f"{var} = {pulp.value(x[var]):.4f}"
            )

    else:
        st.warning(f"Statut de résolution : {status}")
