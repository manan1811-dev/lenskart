import mysql.connector
import json

def create_database():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz"
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS lenskart")
    conn.close()

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="lenskart"
    )

def create_lenskart_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS lenskart_products (
        id INT AUTO_INCREMENT PRIMARY KEY,
        productid BIGINT UNIQUE,
        
        name VARCHAR(255),
        modelname VARCHAR(255),
        brandname VARCHAR(255),

        prices JSON,
        specifications JSON,

        images JSON,
        videos JSON,

        rating JSON,
        reviewgraph JSON,
        reviews JSON,

        highlights JSON,
        delivery JSON,

        similar_product JSON,

        all_colors JSON,
        all_sizes JSON,

        stores JSON,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

def insert_lenskart_product(output):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO lenskart_products (
        productid, name, modelname, brandname,
        prices, specifications, images, videos,
        rating, reviewgraph, reviews, highlights,delivery,
        similar_product, all_colors, all_sizes, stores
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,%s, %s, %s, %s, %s, %s)"""
    cursor.execute(query, (
        output.get('productid'),
        output.get('name'),
        output.get('modelname'),
        output.get('brandname'),

        json.dumps(output.get('prices')),
        json.dumps(output.get('specifictions')),

        json.dumps(output.get('images')),
        json.dumps(output.get('videos')),

        json.dumps(output.get('rating')),
        json.dumps(output.get('reviewgraph')),
        json.dumps(output.get('reviews')),

        json.dumps(output.get('highlights')),
        json.dumps(output.get('delivery')),
        json.dumps(output.get('similar_product')),

        json.dumps(output.get('all_colors')),
        json.dumps(output.get('all_sizes')),
        json.dumps(output.get('stores'))
    ))

    conn.commit()
    conn.close()