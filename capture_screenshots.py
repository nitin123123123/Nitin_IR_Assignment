import argparse
from pathlib import Path
import time

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:8503")
args = parser.parse_args()

options = Options()
options.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1440,1000")

driver = webdriver.Chrome(options=options)
driver.set_page_load_timeout(60)
driver.get(args.url)
time.sleep(8)

tabs = [
    ("1. Workflow", "01_workflow.png"),
    ("2. Preprocessing", "02_preprocessing.png"),
    ("3. Phrase Queries", "03_phrase_queries.png"),
    ("4. Dictionary Structures", "04_dictionary_structures.png"),
    ("5. Tolerant Retrieval", "05_tolerant_retrieval.png"),
]

for tab_name, filename in tabs:
    clicked = driver.execute_script(
        """
        const label = arguments[0];
        for (const e of document.querySelectorAll("*")) {
            if (e.children.length === 0 && e.textContent && e.textContent.trim() === label) {
                e.click();
                return true;
            }
        }
        return false;
        """,
        tab_name,
    )
    if not clicked:
        raise RuntimeError(f"Could not find tab: {tab_name}")
    time.sleep(4)
    driver.save_screenshot(str(OUT / filename))

driver.quit()
print("Captured screenshots in", OUT)
