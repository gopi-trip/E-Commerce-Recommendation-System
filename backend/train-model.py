import json
import pandas as pd
from surprise import Dataset, Reader, SVD, dump

# --- 1. PREPARE THE DATA FOR TRAINING ---

print("Loading data...")
# Load product data to know all possible item IDs
with open('products.json', 'r') as f:
    products_data = json.load(f)

# In a real system, this would be a massive table of user-item interactions.
# We've expanded it slightly to make the training more meaningful.
user_interactions = {
    'user_101': {'past_purchases': [1, 2, 5, 9, 15]},
    'user_102': {'past_purchases': [3, 4, 11, 17, 16]},
    'user_103': {'past_purchases': [6, 7, 21, 27, 28]},
    'user_104': {'past_purchases': [10, 18, 19, 20, 54]},
    'user_105': {'past_purchases': [1, 5, 13, 15, 32]} # This user is similar to user_101
}

# The 'surprise' library needs data in a specific format: (user, item, rating).
# Since we don't have explicit ratings (like 1-5 stars), we'll assume a "rating" of 1.0 for every purchase.
records = []
for user, data in user_interactions.items():
    for item_id in data['past_purchases']:
        records.append((user, item_id, 1.0))

# Convert to a pandas DataFrame
df = pd.DataFrame(records, columns=['userID', 'itemID', 'rating'])

# --- 2. TRAIN THE MACHINE LEARNING MODEL ---

# The Reader object helps surprise parse the rating scale.
reader = Reader(rating_scale=(1, 1))

# The Dataset object is a surprise-specific data structure.
data = Dataset.load_from_df(df[['userID', 'itemID', 'rating']], reader)

# We use the build_full_trainset() method to train on the whole dataset.
trainset = data.build_full_trainset()

# We'll use the SVD algorithm, a powerful matrix factorization technique.
# n_factors: The number of latent factors (a measure of model complexity).
# n_epochs: The number of iterations of the optimization process.
algorithm = SVD(n_factors=50, n_epochs=20, random_state=42)

print("Training the SVD model...")
# Train the model on our data
algorithm.fit(trainset)
print("Training complete.")

# --- 3. SAVE THE TRAINED MODEL ---

# Now that the model is trained, we save it to a file.
# This allows our other scripts (like evaluation.py or app.py) to use it
# without needing to retrain it every time.
model_filename = "svd_model.pkl"
print(f"Saving the trained model to {model_filename}...")
dump.dump(model_filename, algo=algorithm)

print("\nModel training and saving process is complete.")
print("You can now run evaluation.py to see its performance.")
