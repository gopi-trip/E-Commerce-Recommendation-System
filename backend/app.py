from flask import Flask, jsonify
from flask_cors import CORS
import json

# Initialize the Flask application
app = Flask(__name__)
# Enable Cross-Origin Resource Sharing (CORS) to allow our frontend to communicate with this backend
CORS(app)

# Load product data from the JSON file
with open('backend\products.json', 'r') as f:
    products_data = json.load(f)

def get_product_by_id(product_id):
    """Helper function to find a product by its ID."""
    for product in products_data:
        if product['id'] == product_id:
            return product
    return None

def get_similar_products_logic(target_product_id, count):
    """
    This is the same recommendation logic from our JavaScript, now implemented in Python.
    In a real ML system, this function would be replaced with a call to a trained model.
    """
    target_product = get_product_by_id(target_product_id)
    if not target_product:
        return []

    scored_products = []
    for product in products_data:
        if product['id'] == target_product_id:
            continue

        score = 0
        # Heavily prioritize the same category
        if product['category'] == target_product['category']:
            score += 10
            # Bonus for same brand within the same category
            if product['brand'] == target_product['brand']:
                score += 5
            # Bonus for similar price within the same category
            if abs(product['price'] - target_product['price']) < 50:
                score += 2
        # Small score for same brand in a different category
        elif product['brand'] == target_product['brand'] and product['brand'] != 'N/A':
            score += 1
        
        if score > 0:
            scored_products.append({'product': product, 'score': score})

    # Sort products by score in descending order
    scored_products.sort(key=lambda x: x['score'], reverse=True)
    
    # Extract just the product information and return the top 'count'
    recommended_products = [item['product'] for item in scored_products]
    return recommended_products[:count]

def get_also_bought_products_logic(target_product_id, count):
    """
    This is the same "also bought" logic, now in Python.
    """
    target_product = get_product_by_id(target_product_id)
    if not target_product or 'alsoBought' not in target_product:
        return []

    also_bought_ids = target_product['alsoBought']
    
    recommended_products = []
    for product_id in also_bought_ids:
        product = get_product_by_id(product_id)
        if product:
            recommended_products.append(product)
            
    return recommended_products[:count]

# --- API Endpoints ---

@app.route('/api/products', methods=['GET'])
def get_all_products():
    """API endpoint to get all visible products."""
    visible_products = [p for p in products_data if p.get('isVisible', False)]
    return jsonify(visible_products)

@app.route('/api/recommendations/similar/<int:product_id>', methods=['GET'])
def get_similar_products_api(product_id):
    """API endpoint for similar product recommendations."""
    recommendations = get_similar_products_logic(product_id, 4)
    return jsonify(recommendations)

@app.route('/api/recommendations/also-bought/<int:product_id>', methods=['GET'])
def get_also_bought_products_api(product_id):
    """API endpoint for 'customers also bought' recommendations."""
    recommendations = get_also_bought_products_logic(product_id, 4)
    return jsonify(recommendations)
    
@app.route('/api/recommendations/popular', methods=['GET'])
def get_popular_products_api():
    """API endpoint for popular product recommendations."""
    sorted_products = sorted(products_data, key=lambda p: p['popularity'], reverse=True)
    return jsonify(sorted_products[:4])


if __name__ == '__main__':
    # Run the Flask app on port 5001 to avoid conflicts with other services
    app.run(debug=True, port=5001)
