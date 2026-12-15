from abc import ABC ,abstractmethod
import csv
import json
import requests

class Dataset(ABC):
    def __init__(self,source):
        self.source=source
        self.rows=[]


    @abstractmethod
    def load(self):
        pass

class CSV_data(Dataset):
    def load(self):

        with open(self.source, "r") as file:
            self.rows = list(csv.DictReader(file))

        return self.rows


class json_data(Dataset):
    def load(self):
        with open(self.source, "r", encoding="utf-8") as file:
            self.rows = json.load(file)

        return self.rows


class API_data(Dataset):
    def load(self):
        response = requests.get(self.source, timeout=10)
        response.raise_for_status()
        self.rows= response.json()

        return self.rows









