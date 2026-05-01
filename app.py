import requests
from bs4 import BeautifulSoup
import csv
import os
from dotenv import load_dotenv
import boto3

url = "https://www.carsensor.net/usedcar/index.html?STID=CS210610&AR=&BRDC=&CARC=PO_S007&NINTEI=&CSHOSHO="
response = requests.get(url)
response.encoding = response.apparent_encoding
soup = BeautifulSoup(response.text, "html.parser")

items = soup.find_all("div", class_="cassetteWrap")

# --- 追加：CSVファイルを作る準備 ---
# 'w'は書き込み(write)モード。newline=''は余計な改行を防ぐ。
with open('boxster_list.csv', 'w', encoding='utf_8_sig', newline='') as f:
    writer = csv.writer(f)
    # 1行目（ヘッダー）を書き込む
    writer.writerow(["No", "価格", "走行距離", "車名"])

    print(f"--- 取得結果： {len(items)} 台をCSVに保存します ---")

    for i, item in enumerate(items, 1):
        # 車名
        title_tag = item.find("h3")
        car_name = title_tag.get_text(strip=True) if title_tag else "不明"
        
        # 価格（クラス名はカーセンサーの仕様に合わせる必要があります）
        price_tag = item.find("span", class_="cassetteItem__priceText")
        price = price_tag.get_text(strip=True) if price_tag else "価格不明"

        # 走行距離（複数あるスペック値の中から特定）
        specs = item.find_all("span", class_="cassetteItem__specValue")
        km = specs[1].get_text(strip=True) if len(specs) > 1 else "不明"

        # CSVに1行分を書き込む
        writer.writerow([i, price, km, car_name])
        print(f"保存中: {i}")

print("--- 完了！ 'boxster_list.csv' が作成されました ---")

# --- AWS 設定 ---
load_dotenv()

# .env から値を読み込む
ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

# ファイル名は固定値なのでそのまま定義
FILE_NAME = "boxster_list.csv"

def upload_to_s3():
    """
    作成したCSVファイルをS3へアップロードする。
    エラーが発生した場合は、その内容を具体的に表示する。
    """
    try:
        print(f"--- AWS S3へアップロード中: {BUCKET_NAME} ---")
        
        # S3クライアントの作成
        s3 = boto3.client(
            's3',
            aws_access_key_id=ACCESS_KEY,
            aws_secret_access_key=SECRET_KEY
        )
        
        # アップロード実行
        s3.upload_file(FILE_NAME, BUCKET_NAME, FILE_NAME)
        print("--- アップロード完了！成功です ---")

    except Exception as e:
        # 万が一エラーが起きた際、何が原因かを表示する（インフラ的な調査に役立つ）
        print(f"【エラー発生】アップロードに失敗しました: {e}")

# --- メイン処理の実行 ---
if __name__ == "__main__":
    try:
        # ここにこれまでのスクレイピング処理をまとめた関数を入れるか、
        # 直接処理を書いていればそのままでもOKです。
        # 最後にアップロードを呼び出す
        upload_to_s3()
    except KeyboardInterrupt:
        print("\nユーザーによって処理が中断されました。")