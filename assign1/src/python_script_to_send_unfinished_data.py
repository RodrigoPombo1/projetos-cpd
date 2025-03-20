# o código deste ficheiro foi feito com bastante ajuda do chatgpt
# este ficheiro serve para automatizar o processo de angariação de dados
# corre os programas várias vezes com valores diferentes e vai guardando os resultados num ficheiro data.csv (criado automaticamente dentro da pasta bin)
# este ficheiro data.csv depois será importado para um programa como excel para poder ser trabalhado e analisado

import os
import subprocess
import csv
import requests
import time

CSV_FILE_AND_PATH = "bin/"
CSV_FILE_AND_PATH_TO_IGNORE = "bin/data.csv"
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1351688766850601123/4GRX6qtJVc9IS3HmZz3Qcl1R7lA7cna7LNYM8VEX2i9OKxMePn6ddgGsDrc1gDzagh_l"
MAX_RETRIES = 5  # Number of retries
RETRY_DELAY = 5  # Delay in seconds before retrying


def get_csv_file():
    for file_name in os.listdir(CSV_FILE_AND_PATH):
        file_path = os.path.join(CSV_FILE_AND_PATH, file_name)
        if file_path != CSV_FILE_AND_PATH_TO_IGNORE and file_path.endswith('.csv'):
            return file_path
    return None

def main():    
    csv_file_path = get_csv_file()
    if not csv_file_path:
        print("No valid CSV file found!")
        return

    for attempt in range(MAX_RETRIES):
        try:
            with open(csv_file_path, "rb") as file:
                data = {"content": f"{csv_file_path}file"}
                files = {"file": file}
                response = requests.post(DISCORD_WEBHOOK_URL, data=data, files=files)

            if response.status_code == 200 or response.status_code == 204:
                print("File sent successfully!")
                break  # Exit loop if successful
            else:
                print(f"Failed to send file, status code: {response.status_code}, response: {response.text}")

        except Exception as e:
            print(f"Error: {e}")

        if attempt < MAX_RETRIES - 1:
            print(f"Retrying in {RETRY_DELAY} seconds...")
            time.sleep(RETRY_DELAY)
        else:
            print("Max retries reached. Failed to send file.")

if __name__ == "__main__":
    main()