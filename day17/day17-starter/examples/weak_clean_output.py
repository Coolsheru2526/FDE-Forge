# What Copilot Chat gave one learner for the prompt: "clean the data"
# Lab A hunt: read this file. Do NOT copy it into src/.
import pandas as pd


def clean_data(path):
    df = pd.read_csv(path)
    df = df.dropna()
    df = df.drop_duplicates()
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, format="mixed")
    df = df[df["Sales"] > 0]
    df = df[df["Customers"] >= 0]
    df = df.rename(columns={"Sales": "sales_amount", "Store": "store_id"})
    df["avg_basket"] = df["sales_amount"] / df["Customers"]
    df["StateHoliday"] = df["StateHoliday"].replace({"a": 1, "b": 1, "c": 1})
    df = df.reset_index(drop=True)
    return df


if __name__ == "__main__":
    out = clean_data("data/train_sample.csv")
    print("rows in: 30   rows out:", len(out))
    print(out.head())
