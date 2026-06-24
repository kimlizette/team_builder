import logging
import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonDataScraper:
    def __init__(self):
        self.opponents_url: str = "https://pokemondb.net/emerald/gymleaders-elitefour"
        self.items_berries_url: str = "https://bulbapedia.bulbagarden.net/wiki/List_of_items_by_pocket_in_Pok%C3%A9mon_Ruby,_Sapphire,_and_Emerald"
        self.abilities_url: str = "https://pokemondb.net/ability#gen=3"
        self.attacks_url = "https://pokemondb.net/move/generation/3"

    def scrape_trainers(self) -> list:
        try:
            response = requests.get(self.opponents_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            trainers = soup.find_all("div", class_="infocard-list-trainer-pkmn")
            if not trainers:
                log.warning(
                    "No trainer containers identified. HTML structure may have updated."
                )
            return trainers
        except requests.exceptions.RequestException as err:
            log.error(f"Network or HTTP issue while fetching trainers: {err}")
            raise

        except Exception as err:
            log.error(f"Unexpected structural parser crash: {err}")
            raise

    def scrape_items_and_berries(self) -> tuple:
        try:
            response = requests.get(self.items_berries_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            tables = soup.find_all("table", class_="mw-collapsible")

            if len(tables) < 2:
                raise ValueError(
                    f"Expected at least two collapsible tables on Bulbapedia, but found {len(tables)}."
                )

            return tables[1], tables[0]  # items and berries

        except requests.exceptions.RequestException as net_err:
            log.error(f"Network issue while connecting to Bulbapedia: {net_err}")
            raise

        except ValueError as struct_err:
            log.error(f"Bulbapedia page structure mismatch: {struct_err}")
            raise

        except Exception as err:
            log.error(
                f"An unexpected exception occurred while parsing items/berries: {err}"
            )
            raise

    def scrape_abilities(self) -> list:
        try:
            response = requests.get(self.abilities_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            tables: list = soup.find_all("table")

            if not tables:
                raise ValueError("Could not find any data tables.")
            return tables

        except requests.exceptions.RequestException as net_err:
            log.error(f"Network issue while connecting to PokemonDB: {net_err}")
            raise

        except ValueError as struct_err:
            log.error(f"PokemonDB page structure mismatch: {struct_err}")
            raise

        except Exception as err:
            log.error(
                f"An unexpected exception occurred while parsing abilities: {err}"
            )
            raise

    def scrape_moves(self) -> list:
        try:
            response = requests.get(self.attacks_url)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")
            moves_table = soup.find("table", id="moves")

            if not moves_table:
                raise ValueError(
                    "Could not locate the primary moves data table with id='moves'."
                )

            log.info("Successfully extracted Generation 3 moves table element.")
            return moves_table

        except requests.exceptions.RequestException as net_err:
            log.error(f"Network issue while connecting to PokemonDB: {net_err}")
            raise

        except ValueError as struct_err:
            log.error(f"PokemonDB page structure mismatch: {struct_err}")
            raise

        except Exception as err:
            log.error(
                f"An unexpected exception occurred while parsing abilities: {err}"
            )
            raise
