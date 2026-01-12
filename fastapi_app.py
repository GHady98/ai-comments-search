
from pathlib import Path
import pandas as pd
from fastapi import FastAPI

app = FastAPI()

CSV_PATH = Path(__file__).with_name("comments.csv")

@app.get("/comments")
def get_comments():
    df = pd.read_csv(CSV_PATH)
    return df.to_dict(orient="records")
