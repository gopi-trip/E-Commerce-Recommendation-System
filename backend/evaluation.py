import json
from sklearn.metrics import precision_score, recall_score, f1_score, accuracy_score

# --- 1. LOAD OUR DATA ---
with open('backend\products.json', 'r') as f:
    products_data = json.load(f)

user_interactions = {
    'user_101': {'past_purchases': [1, 2, 5, 9, 15]},
    'user_102': {'past_purchases': [3, 4, 11, 17, 16]},
    'user_103': {'past_purchases': [6, 7, 21, 27, 28]},
    'user_104': {'past_purchases': [10, 18, 19, 20, 54]},
    'user_105': {'past_purchases': [1, 5, 13, 15, 32]}
}

# --- 2. THE RECOMMENDATION MODELS ---

def get_product_by_id(product_id):
    for product in products_data:
        if product['id'] == product_id:
            return product
    return None

# --- MODEL 1: CONTENT-BASED SIMILARITY (The Original Model) ---
def get_content_based_recs(target_product_id, count, training_items=[]):
    target_product = get_product_by_id(target_product_id)
    if not target_product:
        return []
    scored_products = []
    for product in products_data:
        if product['id'] == target_product_id:
            continue
        score = 0
        if product['category'] == target_product['category']: score += 10
        if product['brand'] == target_product['brand']: score += 5
        if abs(product['price'] - target_product['price']) < 50: score += 2
        if score > 0:
            scored_products.append({'product': product, 'score': score})
    scored_products.sort(key=lambda x: x['score'], reverse=True)
    return [item['product'] for item in scored_products][:count]

# --- MODEL 2: COLLABORATIVE FILTERING (Simulated) ---
def get_collaborative_filtering_recs(target_product_id, count, training_items=[]):
    target_product = get_product_by_id(target_product_id)
    if not target_product or 'alsoBought' not in target_product:
        return []
    
    also_bought_ids = target_product['alsoBought']
    recommendations = [get_product_by_id(pid) for pid in also_bought_ids if get_product_by_id(pid)]
    return recommendations[:count]


# --- 3. OFFLINE EVALUATION ---

def run_evaluation(model_func, model_name, user_id):
    print(f"\n--- Evaluating: {model_name} for {user_id} ---")

    user_history = user_interactions[user_id]['past_purchases']
    training_items = user_history[:-1] 
    ground_truth_items = [user_history[-1]]

    print(f"User History: {user_history}")
    print(f"  - Training with items: {training_items}")
    print(f"  - Ground Truth (predicting this): {ground_truth_items}")

    last_known_item_id = training_items[-1]
    k = 5
    
    recommendations = model_func(last_known_item_id, k, training_items)
    recommended_ids = [p['id'] for p in recommendations] if recommendations else []

    print(f"  - Recommendations: {recommended_ids}")

    # Calculate Metrics
    all_product_ids_list = [p['id'] for p in products_data]
    y_true = [1 if p_id in ground_truth_items else 0 for p_id in all_product_ids_list]
    y_pred = [1 if p_id in recommended_ids else 0 for p_id in all_product_ids_list]

    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    accuracy = accuracy_score(y_true, y_pred)

    print("\n--- Performance Metrics ---")
    print(f"Precision: {precision:.2f}  (Quality of recommendations)")
    print(f"Recall:    {recall:.2f}  (Coverage of relevant items)")
    print(f"F1 Score:  {f1:.2f}  (Balance of Precision and Recall)")
    print(f"Accuracy:  {accuracy:.2f}  (Shows the 'Accuracy Paradox')")

    if precision > 0:
        print("\nSUCCESS: The model correctly predicted the item the user bought!")
    else:
        print("\nFAILURE: The model failed to predict the item the user bought.")

def main():
    print("###################################################")
    print("### E-COMMERCE RECOMMENDATION MODEL COMPARISON ###")
    print("###################################################")
    
    test_user = 'user_101'
    run_evaluation(get_content_based_recs, "Model 1: Content-Based Similarity", test_user)
    run_evaluation(get_collaborative_filtering_recs, "Model 2: Collaborative (Simulated)", test_user)
    
    print("\n\n--- CONCLUSION ---")
    print("Compare the precision of the two models.")
    print("This script helps you evaluate different rule-based approaches")
    print("before implementing a more complex ML solution.")

if __name__ == '__main__':
    main()

