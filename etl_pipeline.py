import random
from pymongo import MongoClient

# ------- Extract/Generate sample data (no download needed) -------
categories = ['Electronics', 'Clothing', 'Books', 'Home', 'Toys']
products = []
for i in range(1, 501):
    products.append({
        "product_id": i,
        "name": f"Product_{i}",
        "category": random.choice(categories),
        "price": round(random.uniform(100, 5000), 2),
        "stock": random.randint(0, 200),
        "rating": round(random.uniform(1, 5), 1),
        "reviews": [
            {"user": f"user_{random.randint(1,50)}", "comment": "Good product", "rating": random.randint(1,5)}
            for _ in range(random.randint(0,3))
        ]
    })

print("Sample record:", products[0])
print("Total records generated:", len(products))

# ------- Load into MongoDB (Data Lake) -------
client = MongoClient('mongodb://localhost:27017/')
db = client['ecommerce_datalake']
collection = db['raw_products']
collection.delete_many({})
collection.insert_many(products)
print("Raw data loaded into MongoDB!")
print("Total documents:", collection.count_documents({}))

# ------- Transform - Aggregation Pipeline -------
pipeline1 = [
    {"$group": {"_id": "$category", "avg_price": {"$avg": "$price"}, "total_stock": {"$sum": "$stock"}}},
    {"$sort": {"avg_price": -1}}
]
print("\nCategory-wise average price & stock:")
for doc in collection.aggregate(pipeline1):
    print(doc)

pipeline2 = [
    {"$match": {"rating": {"$gte": 4}}},
    {"$project": {"name": 1, "category": 1, "rating": 1}},
    {"$sort": {"rating": -1}},
    {"$limit": 10}
]
print("\nTop rated products:")
for doc in collection.aggregate(pipeline2):
    print(doc)

# ------- Save cleaned data -------
cleaned = list(collection.find({"stock": {"$gt": 0}}))
cleaned_collection = db['cleaned_products']
cleaned_collection.delete_many({})
cleaned_collection.insert_many(cleaned)
print("\nCleaned data saved! Total:", cleaned_collection.count_documents({}))