import os
import glob
import pickle
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.preprocessing import PowerTransformer, MinMaxScaler
from lightfm.data import Dataset
from lightfm.cross_validation import random_train_test_split
from lightfm import LightFM
import matplotlib.pyplot as plt
from lightfm.evaluation import precision_at_k

dir = os.path.dirname(os.path.abspath(__file__))

def apply_lightFM(df: pd.DataFrame):
    product_ratings = df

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
    model = LightFM(loss='warp') 
    model.fit(interactions, epochs=30, num_threads=4)
    
    # output 폴더 경로
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_folder = os.path.join(script_dir, "output")
    os.makedirs(output_folder, exist_ok=True)

    # 현재 시간 문자열
    now_str = datetime.now().strftime("%Y-%m-%d_%H-%M")

    # 파일 경로
    model_file = os.path.join(output_folder, f"lightfm_model_{now_str}.pkl")

    # 모델 + Dataset 저장
    with open(model_file, 'wb') as f:
        pickle.dump({'model': model, 'dataset': dataset}, f)

    print(f"LightFM 모델과 Dataset 저장 완료: {model_file}")


def get_productIds_by_lightFM(user_id: int,top_n: int):
    output_folder = os.path.join(dir, "output")
    
    all_models = [
        f for f in os.listdir(output_folder)
        if f.startswith("lightfm_model_") and f.endswith(".pkl")
    ]
    if not all_models:
        raise FileNotFoundError(f"{output_folder}에 저장된 LightFM 모델이 없습니다.")

    latest_model_file = max(all_models, key=lambda x: os.path.getctime(os.path.join(output_folder, x)))
    model_file_path = os.path.join(output_folder, latest_model_file)    
    
     # pickle에서 모델과 dataset 불러오기
    with open(model_file_path, 'rb') as f:
        saved = pickle.load(f)
    model = saved['model']
    dataset = saved['dataset']

    n_users, n_items = dataset.interactions_shape()
    user_x = dataset.mapping()[0][user_id]

    # 사용자 인덱스 가져오기
    if user_id not in dataset.mapping()[0]:
        raise ValueError(f"Unknown user_id: {user_id}")

    user_x = dataset.mapping()[0][user_id]

    # 예측 점수 계산
    n_users, n_items = dataset.interactions_shape()
    scores = model.predict(user_x, np.arange(n_items))
    top_items = np.argsort(-scores)[:top_n]

    # item_id로 매핑 후 int 변환
    item_id_mapping = {v: k for k, v in dataset.mapping()[2].items()}
    recommended_products = list(map(int, [item_id_mapping[i] for i in top_items]))

    return recommended_products

#sample_user = product_ratings['user_id'].iloc[0]
#print("테스트 사용자 ID:", sample_user)
#print("추천 결과:", recommend_user(sample_user, model, dataset))