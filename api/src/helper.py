import json
from pathlib import Path

import pandas as pd

storage_dir = Path(__file__).resolve().parent.parent / "storage"


def csv_to_df(csv_name: str) -> pd.DataFrame:
    """
    Reads a CSV file from the storage directory and returns it as a pandas DataFrame.

    Args:
        csv_name (str): The name of the CSV file to read.

    Returns:
        pd.DataFrame: The DataFrame containing the CSV data.
    """
    return pd.read_csv(storage_dir / f"{csv_name}.csv")


def df_to_csv(df_data: pd.DataFrame, csv_name: str):
    """
    Saves a pandas DataFrame to a CSV file in the storage directory.

    Args:
        df_data (pd.DataFrame): The DataFrame to save.
        csv_name (str): The name of the CSV file to create.
    """
    df_data.to_csv(storage_dir / f"{csv_name}.csv", index=True)


def dict_to_json(dict_data: list, json_name: str):
    """
    Saves a dictionary to a JSON file in the storage directory.

    Args:
        dict_data (list): The dictionary to save.
        json_name (str): The name of the JSON file to create.
    """
    with open(storage_dir / f"{json_name}.json", "w") as file:
        json.dump(dict_data, file)


def json_to_dict(json_name: str):
    """
    Reads a JSON file from the storage directory and returns it as a dictionary.

    Args:
        json_name (str): The name of the JSON file to read.

    Returns:
        _type_: The dictionary containing the JSON data.
    """
    with open(storage_dir / f"{json_name}.json", "r", encoding="utf-8") as file:
        return json.load(file)


def normalise_text(column: str, df: pd.DataFrame) -> pd.Series:
    """
    Static function to normalise text in a DataFrame column.
    Lowercases, removes punctuation, replaces special characters, and trims whitespace.

    Args:
        column (str): column name to normalise
        df (pd.DataFrame): DataFrame containing the column to normalise

    Returns:
        pd.Series: Normalised column
    """
    return (
        df[column]
        .astype(str)
        .str.lower()
        .str.replace(".", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.replace("-", " ", regex=False)
        .str.replace("'", "", regex=False)
        .str.replace("é", "e", regex=False)
        .str.replace("&", "and", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
