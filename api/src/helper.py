import json
from pathlib import Path

import numpy as np
import pandas as pd

storage_dir = Path("storage")


def csv_to_df(csv_name: str) -> pd.DataFrame:
    return pd.read_csv(storage_dir / f"{csv_name}.csv")


def df_to_csv(df_data: pd.DataFrame, csv_name: str):
    df_data.to_csv(storage_dir / f"{csv_name}.csv", index=False)


def dict_to_json(dict_data: list, json_name: str):
    with open(storage_dir / f"{json_name}.json", "w") as file:
        json.dump(dict_data, file)


def json_to_dict(json_name: str):
    with open(storage_dir / f"{json_name}.json", "r", encoding="utf-8") as file:
        return json.load(file)


def save_np(out_name: str, np_array: list):
    np.save(storage_dir / f"{out_name}.npy", np.array(np_array))
