import os
import pandas as pd
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "online_retail_db"
DATA_PATH = os.path.join("data", "Online Retail.xlsx") 
RANDOM_SEED = 42


def load_and_clean(path: str) -> pd.DataFrame:
    print(f"Loading dataset from: {path}")
    if path.endswith(".xlsx"):
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path, encoding="ISO-8859-1")

    # Enforce BSON-friendly types without dropping missing CustomerID rows
    df["InvoiceNo"] = df["InvoiceNo"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    df["Description"] = df["Description"].fillna("").astype(str)
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["UnitPrice"] = pd.to_numeric(df["UnitPrice"], errors="coerce").fillna(0.0).astype(float)
    df["Country"] = df["Country"].astype(str)

    # Convert CustomerID to nullable int (missing stored as None -> BSON null)
    df["CustomerID"] = df["CustomerID"].apply(
        lambda x: int(x) if pd.notnull(x) else None
    )
    return df


def seed_collection(db, name: str, df: pd.DataFrame):
    coll = db[name]
    coll.drop()
    records = df.to_dict(orient="records")
    coll.insert_many(records, ordered=False)
    print(f"Seeded {name}: {coll.count_documents({}):,} documents")


def main():
    df = load_and_clean(DATA_PATH)
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]

    df_100k = df.sample(n=100_000, random_state=RANDOM_SEED)
    df_250k = df.sample(n=250_000, random_state=RANDOM_SEED)

    seed_collection(db, "retail_100k", df_100k)
    seed_collection(db, "retail_250k", df_250k)
    seed_collection(db, "retail_full", df)

    print("Data seeding complete.")
    client.close()


if __name__ == "__main__":
    main()