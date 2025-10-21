import os
import glob
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import PowerTransformer, MinMaxScaler
from lightfm.data import Dataset
from lightfm.cross_validation import random_train_test_split
from lightfm import LightFM
import matplotlib.pyplot as plt
from lightfm.evaluation import precision_at_k

# 스크립트 기준 폴더
script_dir = os.path.dirname(os.path.abspath(__file__))

# CSV 폴더 경로
csv_folder = os.path.abspath(os.path.join(script_dir, "../../csv_files"))

# 최신 CSV 파일 선택
all_files = glob.glob(os.path.join(csv_folder, "*.csv"))
if not all_files:
    raise FileNotFoundError(f"{csv_folder}에 CSV 파일이 없습니다.")
latest_file = max(all_files, key=os.path.getctime)

product_ratings = pd.read_csv(latest_file)

# 데이터 전처리
product_score_median = product_ratings['score'].median()
product_ratings['positiveVotes'] = product_ratings['score'].map(lambda x: x >= product_score_median)

# lightFM 
dataset = Dataset()
dataset.fit(users=product_ratings['user_id'].unique(), items=product_ratings['product_id'].unique())

# interactions
interactions, weights = dataset.build_interactions(
    [(row['user_id'], row['product_id'], int(row['positiveVotes'])) for idx, row in product_ratings.iterrows()]
)

# 모델 학습
model = LightFM(loss='warp')  # implicit 데이터 학습
model.fit(interactions, epochs=30, num_threads=4)

def recommend_user(user_id, model, dataset, top_n=5):
    n_users, n_items = dataset.interactions_shape()
    user_x = dataset.mapping()[0][user_id]
    
    scores = model.predict(user_x, np.arange(n_items))
    top_items = np.argsort(-scores)[:top_n]
    
    # item_id로 매핑
    item_id_mapping = {v: k for k, v in dataset.mapping()[2].items()}
    recommended_products = list(map(int, [item_id_mapping[i] for i in top_items]))
    
    return recommended_products

sample_user = product_ratings['user_id'].iloc[0]
print("테스트 사용자 ID:", sample_user)
print("추천 결과:", recommend_user(sample_user, model, dataset))