document.addEventListener('DOMContentLoaded', () => {
    // The base URL of our new Python backend
    const API_BASE_URL = 'http://127.0.0.1:5001/api';

    // --- GLOBAL STATE ---
    // We store the product data globally once fetched, so we don't need to re-fetch it constantly.
    let allProductsData = [];

    // --- DOM ELEMENT SELECTORS ---
    const productGrid = document.getElementById('product-grid');
    const recommendationSection = document.getElementById('recommendation-section');
    const selectedProductDisplay = document.getElementById('selected-product-display');
    const similarContainer = document.getElementById('similar-products-container');
    const alsoBoughtContainer = document.getElementById('also-bought-container');
    const popularContainer = document.getElementById('popular-products-container');

    // --- UTILITY FUNCTIONS ---
    const shuffleArray = (array) => {
        let currentIndex = array.length, randomIndex;
        while (currentIndex !== 0) {
            randomIndex = Math.floor(Math.random() * currentIndex);
            currentIndex--;
            [array[currentIndex], array[randomIndex]] = [
                array[randomIndex], array[currentIndex]];
        }
        return array;
    };

    // --- RENDERING FUNCTIONS ---
    
    const renderStars = (rating) => {
        let starsHtml = '';
        const roundedRating = Math.round(rating);
        for (let i = 1; i <= 5; i++) {
            const starClass = i <= roundedRating ? 'text-yellow-400' : 'text-gray-300';
            starsHtml += `<svg class="w-4 h-4 ${starClass} fill-current" viewBox="0 0 20 20"><path d="M10 15l-5.878 3.09 1.123-6.545L.489 6.91l6.572-.955L10 0l2.939 5.955 6.572.955-4.756 4.635 1.123 6.545z"/></svg>`;
        }
        return `<div class="flex items-center">${starsHtml}</div>`;
    };

    const createProductCard = (product) => {
        const card = document.createElement('div');
        card.className = 'product-card bg-white rounded-lg overflow-hidden shadow-sm cursor-pointer border border-gray-200 flex flex-col';
        card.innerHTML = `
            <img src="${product.imageUrl}" alt="${product.name}" class="w-full h-48 object-contain">
            <div class="p-4 flex flex-col flex-grow">
                <h3 class="font-semibold text-lg">${product.name}</h3>
                <p class="text-gray-500 text-sm mb-2">${product.brand} / ${product.category}</p>
                <div class="flex items-center mb-2">
                    ${renderStars(product.rating)}
                    <span class="text-xs text-gray-500 ml-2">(${product.reviewCount} reviews)</span>
                </div>
                <p class="text-sm text-gray-600 flex-grow mt-2">${product.description.substring(0, 60)}...</p>
                <p class="font-bold text-xl mt-4 self-start">$${product.price.toFixed(2)}</p>
            </div>
        `;
        card.addEventListener('click', () => handleProductClick(product.id));
        return card;
    };

    const renderAllProducts = (products) => {
        productGrid.innerHTML = ''; // Clear existing products
        const shuffledProducts = shuffleArray(products);
        shuffledProducts.forEach(product => {
            productGrid.appendChild(createProductCard(product));
        });
    };
    
    const renderRecommendations = (products, container) => {
        container.innerHTML = ''; // Clear previous recommendations
        if(!products || products.length === 0){
            container.innerHTML = `<p class="text-gray-500 italic col-span-full">No recommendations found.</p>`
            return;
        }
        products.forEach(product => {
            container.appendChild(createProductCard(product));
        });
    };

    // --- EVENT HANDLING ---
    const handleProductClick = async (productId) => {
        // Find the product from our globally stored list
        const product = allProductsData.find(p => p.id === productId);
        if (!product) return;

        // 1. Show the selected product details
        recommendationSection.classList.remove('hidden');
        selectedProductDisplay.innerHTML = `
            <img src="${product.imageUrl}" alt="${product.name}" class="w-full md:w-1/3 h-auto object-contain rounded-lg shadow-md">
            <div class="flex-grow ml-0 md:ml-8 mt-4 md:mt-0">
                <h2 class="text-3xl font-bold">${product.name}</h2>
                <p class="text-lg text-gray-600">${product.brand} / ${product.category}</p>
                <div class="flex items-center my-3">
                    ${renderStars(product.rating)}
                    <span class="text-md text-gray-600 ml-3">${product.rating.toFixed(1)} stars (${product.reviewCount} reviews)</span>
                </div>
                <p class="text-2xl font-bold text-indigo-600 my-4">$${product.price.toFixed(2)}</p>
                <p class="text-gray-700 leading-relaxed">${product.description}</p>
            </div>
        `;

        // 2. Fetch and render recommendations from our new backend API
        try {
            const [similarRes, alsoBoughtRes] = await Promise.all([
                fetch(`${API_BASE_URL}/recommendations/similar/${productId}`),
                fetch(`${API_BASE_URL}/recommendations/also-bought/${productId}`)
            ]);

            const similar = await similarRes.json();
            const alsoBought = await alsoBoughtRes.json();
            
            renderRecommendations(similar, similarContainer);
            renderRecommendations(alsoBought, alsoBoughtContainer);
        } catch (error) {
            console.error("Failed to fetch recommendations:", error);
            similarContainer.innerHTML = `<p class="text-red-500">Could not load recommendations.</p>`;
            alsoBoughtContainer.innerHTML = `<p class="text-red-500">Could not load recommendations.</p>`;
        }
        
        // 3. Scroll to the recommendations section
        window.scrollTo({
            top: recommendationSection.offsetTop - 80,
            behavior: 'smooth'
        });
    };

    // --- INITIALIZATION ---
    const initialize = async () => {
        try {
            // Fetch all products and popular products from the backend on page load
            const [productsRes, popularRes] = await Promise.all([
                fetch(`${API_BASE_URL}/products`),
                fetch(`${API_BASE_URL}/recommendations/popular`)
            ]);

            if (!productsRes.ok || !popularRes.ok) {
                throw new Error('Failed to fetch initial data from the API');
            }

            const products = await productsRes.json();
            // Store the fetched products in the global state
            allProductsData = products;
            const popularProducts = await popularRes.json();

            // Render the main grid and the popular section
            renderAllProducts(allProductsData);
            renderRecommendations(popularProducts, popularContainer);

        } catch (error) {
            console.error("Failed to initialize the store:", error);
            productGrid.innerHTML = `<p class="text-red-500 text-center col-span-full">Error: Could not connect to the backend server. Please make sure it's running.</p>`;
        }
    };

    initialize();
});

