import pandas as pd

ruta = "https://raw.githubusercontent.com/saramolano95261-lab/calidad-de-sueno/cabd169ed6091815e87b10198c01828f45aef157/Sleep_health_and_lifestyle_dataset.csv"
df = pd.read_csv(ruta)

print("=" * 50)
print(df.head())
print("=" * 50)

print("=" * 50)
print(df.info())
print("=" * 50)

print("=" * 50)
print(df.describe())
print("=" * 50)

print("=" * 50)
print(df.columns)
print("=" * 50)

print("=" * 50)
print(df.isnull().sum())
print("=" * 50)

print("=" * 50)
print(df.shape)
print("=" * 50)

print("=" * 50)
print(df["Occupation"])
print("=" * 50)

print("=" * 50)
print(df[["Occupation", "Age"]])
print("=" * 50)

print("=" * 50)
print(df[df["Occupation"] == "Engineer"])
print("=" * 50)

print("=" * 50)
print(df.columns)
print("=" * 50)

print("=" * 50)
print(df.columns == df.columns.str.strip().str.lower().str.replace(" ", "_"))
print("=" * 50)

print("=" * 50)
df = df.rename(columns={"Occupation": "occupation"})
print(df.columns)
print("=" * 50)

df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
df.columns

df = df.dropna(axis=0, how="all")
df = df.dropna(axis=1, how="all")
df.shape

df = df.drop_duplicates()
df.shape

df.isnull().sum()

for col in df.select_dtypes(include=["object", "string"]).columns:
    df[col] = df[col].fillna("Sin registro")

df.isnull().sum()

import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(8, 5))
sns.set_style("whitegrid")
sns.histplot(df.select_dtypes(include="number").iloc[:, 0], kde=True, color="#62109F", alpha=0.7)
plt.title("Distribución", fontsize=16)
plt.xlabel("Variable")
plt.ylabel("Frecuencia")
plt.show()

sns.boxplot(df.select_dtypes(include="number").iloc[:, 0], color="#62109F")
plt.title("Boxplot", fontsize=16)
plt.show()

for col in df.select_dtypes(include="number").columns:
   mediana = df[col].median()
df[col] = df[col].fillna(mediana)

df.isnull().sum()


df.to_csv("dataset_limpio.csv", index=False)

# Filtros y consultas
df.head(3)
df.tail(3)
df.info()
df.describe().round(1)
df.describe(include=["object", "string"])