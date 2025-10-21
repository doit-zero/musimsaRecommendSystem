import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import PowerTransformer
from sklearn.preprocessing import MinMaxScaler

dir = os.path.dirname(os.path.abspath(__file__))

def apply_steam_game_score(df: pd.DataFrame):
    # steam game alorithm 함수 
    def steam_game_score(positiveVotes, totalVotes, standard_score=0.5):
        average = positiveVotes / totalVotes
        score = average - ( average - standard_score )*2**(-np.log10(totalVotes + 1))
        return score

    product_ratings = df
    
    # positiveVotes 생성하기 - 평점 통계값의 중위값(50%)보다 큰 경우를 긍정리뷰로 정의
    product_score_median = product_ratings['score'].median()
    product_ratings['positiveVotes'] = product_ratings['score'].map(lambda x: x >= product_score_median)

    product_rating_summary = (product_ratings.groupby(['product_id'])
        .agg(totalVotes=('score', 'count'),positiveVotes=('positiveVotes', 'sum'))
        .reset_index()
    )

    # steam game score 적용
    product_rating_summary['steam_game_score'] = product_rating_summary.apply(lambda row: steam_game_score(row['positiveVotes'],row['totalVotes']),axis=1)

    sorted_products = product_rating_summary.sort_values(by='steam_game_score', ascending=False)

    # output 폴더 생성 (script/ubcf/output)
    output_folder = os.path.join(dir, "output")
    os.makedirs(output_folder, exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d_%H-%M")

    # CSV 저장
    output_file = os.path.join(output_folder, f"sgs_products_sorted_{now_str}.csv")
    sorted_products.to_csv(output_file, index=False, encoding="utf-8-sig")

    print(f"steam game score 기준 내림차순 추천 결과 CSV 저장 완료: {output_file}")

def get_productIds_by_sgs(top_n: int) -> list:
    output_folder = os.path.join(dir, "output")
    
    # output 폴더 내 모든 CSV 파일 가져오기
    all_csv_files = glob.glob(os.path.join(output_folder, "*.csv"))

    if not all_csv_files:
        raise FileNotFoundError(f"{output_folder} 폴더에 CSV 파일이 존재하지 않습니다.")

    # 최신 생성 파일 선택
    latest_csv = max(all_csv_files, key=os.path.getctime)

    df = pd.read_csv(latest_csv)

    # 상위 top_n개의 product_id 추출
    top_product_ids = df['product_id'].head(top_n).tolist()

    return top_product_ids