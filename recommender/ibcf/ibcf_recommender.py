import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.metrics.pairwise import cosine_similarity

# 스크립트 기준 폴더
dir = os.path.dirname(os.path.abspath(__file__))

def apply_ibcf(df: pd.DataFrame):
    # CSV 불러오기
    product_ratings = df

    # user-item 행렬 생성
    user_item = product_ratings.pivot_table(index='user_id',columns='product_id',values='score',fill_value=0)

    # 상품 간 코사인 유사도 계산
    item_sim = pd.DataFrame(cosine_similarity(user_item.T),
                            index=user_item.columns,
                            columns=user_item.columns)

    # output 폴더 생성 (script/ubcf/output)
    output_folder = os.path.join(dir, "output")
    os.makedirs(output_folder, exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d_%H-%M")

    # CSV 저장
    output_file = os.path.join(output_folder, f"item_sim_{now_str}.csv")
    item_sim.to_csv(output_file, index=False)
    print(f"User-based CF 추천 결과 CSV 저장 완료: {output_file}")
 

def get_productIds_by_ibcf(product_id: int,top_n: int) -> list:
    output_folder = os.path.join(dir, "output")
    
    # output 폴더 내 모든 CSV 파일 가져오기
    all_csv_files = glob.glob(os.path.join(output_folder, "*.csv"))

    if not all_csv_files:
        raise FileNotFoundError(f"{output_folder} 폴더에 CSV 파일이 존재하지 않습니다.")

    # 최신 생성 파일 선택
    latest_csv = max(all_csv_files, key=os.path.getctime)

    item_sim = pd.read_csv(latest_csv)
    
    item_sim.columns = item_sim.columns.map(int)  # 컬럼 이름을 int로 변환

    if product_id not in item_sim.columns:
        return []
    sim_scores = item_sim[product_id].sort_values(ascending=False)
    sim_scores = sim_scores.drop(product_id)  # 자기 자신 제거
    
    return sim_scores.head(top_n).index.tolist()    
