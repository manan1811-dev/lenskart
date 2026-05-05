from request import *
from lxml import html
import json
import re
from models import *
from db import *

create_database()
create_lenskart_table()

url="https://www.lenskart.com/john-jacobs-rimless-jj-e12610-c3-eyeglasses.html"

def extract_json(url):
    data=request(url)
    tree=html.fromstring(data)
    script=tree.xpath("//script[@type='application/json']/text()")
    for i in script:
        final_script=json.loads(i)
    return final_script

def parser():
    json_data=extract_json(url)

    product_id=json_data.get('props',{}).get('pageProps',{}).get('data',{}).get('id')

    all_data=json_data.get('props',{}).get('pageProps',{}).get('data',{}).get('productDetailData',{}).get('result',[])
    for a in all_data:
        if a.get('id')=='gallery':
            name=a.get('data').get('title')
            model_name=a.get('data').get('modelName')
            brand_name=a.get('data').get('brandName')
            prices=a.get('data').get('prices')
            speci = a.get('data', {}).get('specifications', [])

            specifications = []

            # for specifcation
            for spec in speci:
                group = {
                    "key": spec.get("name"),
                    "value": []
                }

                for item in spec.get("items", []):
                    group["value"].append({
                        "key": item.get("name"),
                        "value": item.get("value")
                    })
                specifications.append(group)
            img_data = a.get('data', {}).get('galleryWidget', {}).get('data', [])

            #for images & videos
            images=[]
            videos=[]
            for i in img_data:
                if i.get("type") == "IMAGE":
                    if i.get("imageUrl"):
                        images.append(i.get("imageUrl"))

                elif i.get("type") == "VIDEO":
                    if i.get("videoUrl"):
                        videos.append(i.get("videoUrl"))
            
            #for rating
            rating_value = a.get('data', {}).get('review', {}).get('rating')
            rating = {
                "key": "rating",
                "value": rating_value
            }

            reviewgraph=a.get('data').get('review').get('reviewGraph')
            
            #for reviews
            reviews_data = a.get('data', {}).get('review', {}).get('reviews',[])
            reviews = {}
            for r in reviews_data:
                stars = r.get("noOfStars")
                
                if stars not in reviews:
                    reviews[stars] = []
                
                reviews[stars].append({
                    "reviewer": r.get("reviewee"),
                    "title": r.get("reviewTitle"),
                    "comment": r.get("reviewDetail"),
                    "date": r.get("reviewDate")
                })
        
        #for highlights
        highlight=None
        if a.get('id') == 'feature':
            highlight_data = a.get('data', [])

            highlight = {
                "key": "features",
                "value": [
                    {
                        "key": item.get("label") or None,
                        "value": item.get("imageUrl") or None
                    }
                    for item in highlight_data
                ]
            }
        
        # for all colors
        if a.get('id') == 'additional_options':
            color_data = a.get('data', {}).get('options', [])

            colors = []

            for s in color_data:
                if s.get("label") == "Frame Color": 
                    for item in s.get("optionList", []):
                        colors.append({
                            "key": item.get("title"),
                            "value": item.get("imageUrl")
                        })
                
            color_result = {
                "key": "frame_size",
                "value": colors
            } if colors else None
        
        #for all size
        if a.get('id') == 'additional_options':
            options = a.get('data', {}).get('options', [])

            sizes = []

            for opt in options:
                if opt.get("id") == "framesizeId":
                    for item in opt.get("optionList", []):
                        sizes.append({
                            "key": item.get("title"),
                            "value": item.get("frameWidth")
                        })

            size_result = {
                "key": "frame_size",
                "value": sizes
            } if sizes else None

    #for similar products
    s_product_api =f'https://api-gateway.juno.lenskart.com/v2/products/{product_id}/similar-products'
    params = {
        'page': '0',
        'page-size': '30',
        'layout': '1',
    }
    similar_products = request(s_product_api,params)
    if similar_products:
        similar_products = json.loads(similar_products)
        similar_p = [{'product_id':p.get('id'),'img':p.get('image_url'),'prices':[{'name':i.get('name'),'price':i.get('price')} for i in p.get('prices')]} for p in similar_products.get('result').get('product_list')]

    #for store location
    pincode=380001
    lat_log = get_lat_log(pincode)

    if lat_log:
        try:
            match = re.search(r'\{[\s\S]*\}', lat_log)
            if match:
                lat_data = json.loads(match.group(0))
                for l in lat_data.get('results', []):
                    loc = l.get('geometry', {}).get('location', {})
                    lat = loc.get('lat')
                    lng = loc.get('lng')
        except Exception as e:
            print(f'error-{e}')
            return

    if lat and lng and product_id:
        try:
            store_api = f'https://api-gateway.juno.lenskart.com/v2/products/product/{product_id}/nearbyStoreInventory'
            params = {'lat': lat, 'lon': lng}
            store_data = request(store_api, params)

            if store_data:
                json_store_data = json.loads(store_data)
                stores = [{
                    'code': s.get('code'),
                    'name': s.get('name'),
                    'open_time': s.get('openingTime'),
                    'close_time': s.get('closingTime'),
                    'phone_number': s.get('telephone'),
                    'url': s.get('url'),
                    'store_distance': s.get('storeDistance')
                } for s in json_store_data.get('result', {}).get('storeList', [])] or None
        except Exception as e:
            print(f'Error-{e}')
            return
        
    # For Delivery 
    delivery_api = 'https://api-gateway.juno.lenskart.com/v1/shipping/tat'
    params = {
        'pincode': pincode,
        'productId': product_id,
    }
    avaliblity_check = request(delivery_api,params)

    if avaliblity_check:
        avalible_json_data = json.loads(avaliblity_check)
        for r in avalible_json_data.get('result'):
            promis = {'promis':r.get('promiseTypeLabel'),'image':r.get('imageUrl'),'benifits':[b.get('label') for b in r.get('benefits')]}

    output={
        'productid':product_id,
        'name':name,
        'modelname':model_name,
        'brandname':brand_name,
        'prices':prices,
        'specifictions':specifications,
        'images':images,
        'videos':videos,
        'rating':rating,
        'reviewgraph':reviewgraph,
        'reviews':reviews,
        'highlights':highlight,
        'similar_product':similar_p,
        'all_colors':color_result,
        'all_sizes':size_result,
        'stores':stores,
        'delivery':promis
    }
    product=Product(**output)
    # with open('output.json','w',encoding='utf-8') as f:
    #     json.dump(output, f, indent=4, ensure_ascii=False)
    final_output = product.model_dump()

    insert_lenskart_product(final_output)
parser()

