import schedule
import requests
from bs4 import BeautifulSoup as BS
import pandas as pd
import json
import random
import gspread
import time

def google_sheet(): #google spreadsheet function

    gs = gspread.service_account("key.json")
    return gs.open("scraper-imaday").sheet1

def get_source_code(url): #url for requests function
    headers = {
        'User-Agent': 'Mozilla/5.0 (X11Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/77.0.3865.75Safari/537.36'}
    resp = requests.get(url, headers=headers)
    resp.encoding = resp.apparent_encoding
    soup = BS(resp.text, "html.parser") 
    return soup

def get_product_link(): #function to get product links
    """This function get the product details of all products"""

    category_links=['https://www.imaday.jp/shopbrand/nihonsyu/','https://www.imaday.jp/shopbrand/nihonwine',"https://www.imaday.jp/shopbrand/nct14/"]
    for link in category_links:
        page_number = 1
        while page_number <= 32:
            soup = get_source_code(f"{link}/page{page_number}/recommend/")
            product_link_tags = soup.find_all('div', {'class': 'detail'})
            if product_link_tags:
                for li in product_link_tags:
                    for href in li.find_all('a'):
                        product_url = 'https://www.imaday.jp' + href.get('href')
                        # print(product_url)
                        time.sleep(random.randint(2, 3))
                        data = get_product_detail(product_url)
                        time.sleep(random.randint(2, 3))
                        # print()
                        save_to_google_sheet(list(data.values()))    
                page_number += 1     
            else:
                page_number = 1
                break

def get_product_detail(product_url): #function to get product details

    soup = get_source_code(product_url)
    try:
        product_title = soup.find('div', class_="section clear").h2.text
    except Exception as e:
        product_title = "none"
    try:
        price = soup.find('span', class_='Tax_exclusion').text.split('価格：')[1].split('円')[0].strip()
    except Exception as e:
        price = "none"
    try:
        product_size = soup.find('td', class_='tw_stage').text
    except Exception as e:
        product_size = "none"
    try:
        product_code = soup.select("#itemInfo > p:nth-child(5)")[0].text.split("商品コード：")[1]
    except Exception as e:
        product_code = "none"
    try:
        standard = soup.select("#itm_spec > tbody > tr:nth-child(2) > td > a")[0].text
    except Exception as e:
        standard = "none"
    try:
        frequency = soup.select("#itm_spec > tbody > tr:nth-child(3) > td")[0].text
    except Exception as e:
        frequency = "none"
    try:
        rice_used = soup.select("#itm_spec > tbody > tr:nth-child(4) > td")[0].text
    except Exception as e:
        rice_used = "none"
    try:
        rice_polishing_rate = soup.select("#itm_spec > tbody > tr:nth-child(5) > td")[0].text
    except Exception as e:
        rice_polishing_rate = "none"
    try:
        drinking_temperature = soup.select("#itm_spec > tbody > tr:nth-child(6) > td")[0].text
    except Exception as e:
        drinking_temperature = "none"
    try:
        kuramato = soup.select("#itm_spec > tbody > tr:nth-child(7) > td")[0].text
    except Exception as e:
        kuramato = "none"
    try:
        category = soup.select("#itm_spec > tbody > tr:nth-child(8) > td")[0].text
    except Exception as e:
        category = "none"  
    try:
        product_description = soup.select("#r_detailExt > div > p")[0].text
    except Exception as e:
        product_description = "none"  
    try:
        product_image_link = soup.find('div', class_='section clear').img
        image_url = product_image_link["src"]
    except Exception as e:
        image_url = "none"
    
    data = {"Product Name": product_title, 
            "Price": price,
            "Product Code": product_code,
            "Product Size": product_size, 
            "Standard": standard,
            "Frequency": frequency,
            "Rice Used": rice_used,
            "Rice Polishing Rate": rice_polishing_rate,
            "Drinking Temperature": drinking_temperature,
            "Kuramato": kuramato,
            "Category": category,
            "Product Description": product_description,
            "Product Url": product_url,
            "Image Url": image_url
            }

    print(data)

    return data

    #full_product_details.append(data)
    #print(full_product_details)
    #df =pd.DataFrame.from_dict(full_product_details, orient='columns')
    #df.to_excel("data_scrape.xlsx")
    #print('done')


def save_to_google_sheet(row): #funtion to write product details to google spreadsheet

    sheet = google_sheet()
    sheet.append_row(row)
    print("Saved to google sheet...")


# schedule.every().day.at("00:00").do(get_product_links)

if __name__ == "__main__":
    print("Scraping product every day...")
    while True:
        # schedule.run_pending()
        # time.sleep(1)
        get_product_links()
        time.sleep(86400)

