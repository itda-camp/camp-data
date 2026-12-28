"""pages.jsonl 에서 새 문서의 크기가 어떻게 퍼져 있는지 본다."""
import pandas as pd

pages = pd.read_json("pages.jsonl", lines=True)
print(pages["bytes"].quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.99]))
print("가장 큰 값", pages["bytes"].max())
