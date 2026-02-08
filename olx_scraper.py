from bs4 import BeautifulSoup
from datetime import date
import requests
import dateparser
import json
import sys

def save_html(soup, ads_uls):
    try:
        with open("marketplace.html", "w", encoding="utf-8") as f:
            f.write(soup.prettify())
    except FileNotFoundError:
        with open("marketplace.html", "x", encoding="utf-8") as f:
            f.write(soup.prettify())

    try:
        with open("ads.html", "w", encoding="utf-8") as f:
            try:
                f.write(str(ads_uls[0]))   
            except IndexError:
                print("No HTML parsed, Trying again.\n")
                return False
    except FileNotFoundError:
        with open("ads.html", "x", encoding="utf-8") as f:
            try:
                f.write(str(ads_uls[0]))   
            except IndexError:
                print("No HTML parsed, Trying again.\n")
                return False
    return True


def locations_menu(locations, user_choice):
    if user_choice == 1:
        return locations["Islamabad"]
    elif user_choice == 2:
        return locations["Peshawar"]
    elif user_choice == 3:
        return locations["KP"]
    elif user_choice == 4:
        return locations["Punjab"]
    else:
        return None


def handling_errors(location, price_low, price_high, query, time_period):
    if location is None:
        print("Invalid location choice. Please choose a valid option.")
        return False
    if price_low < 0 or price_high < 0:
        print("Price cannot be negative. Please enter valid prices.")
        return False
    if price_low > price_high:
        print("Price low cannot be greater than price high. Please enter valid prices.")
        return False
    if not query:
        print("Query cannot be empty. Please enter a valid query.")
        return False
    try:
        dateparser.parse(time_period)
    except ValueError:
        print("Invalid time period format. Please enter a valid time period.")
        return False
    return True


def listing_exists(data, filename, query):
    try:
        with open(filename, "r") as f:
            ads_list = json.load(f)
        
        for ad in ads_list[query]:
            if ad.get("Link") == data.get("Link"):
                return True
    except (FileNotFoundError, json.JSONDecodeError, KeyError):
        ads_list[query] = []

    ads_list[query].append(data)

    with open(filename, "w") as f:
        json.dump(ads_list, f, indent=4)

    return False


def new_listings(new_ads, filename, query):
    with open(filename, "r") as f:
        new_ads_list = json.load(f)
        new_ads_list[query] = new_ads
    
    with open(filename, "w") as f:
        json.dump(new_ads_list, f, indent=4)
    


def main():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/121.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-PK,en;q=0.9",
        "Referer": "https://www.google.com/",
        "Connection": "keep-alive",
    }

    locations = {"Islamabad" : "islamabad-capital-territory_g2003003",
                "Peshawar" : "peshawar_g4060643",
                "KP": "khyber-pakhtunkhwa_g2003005",
                "Punjab" : "punjab_g2003006"}

    print("""
------------------------------------
    Locations Menu:
        1. Islamabad
        2. Peshawar
        3. KP
        4. Punjab
------------------------------------    
    """)
    user_choice = int(input("Choose location: "))
    location = locations_menu(locations, user_choice)
    price_low = int(input("Price_low: "))
    price_high = int(input("Price_high: "))
    query = input("Find: ")
    time_period = input("Time period: ")

    if not handling_errors(location, price_low, price_high, query, time_period):
        sys.exit("Exiting program due to invalid input.")

    while True:
        session = requests.Session()
        session.headers.update(headers)
        url = f"https://www.olx.com.pk/{location}/q-{query}?sorting=desc-creation&filter=price_between_{price_low}_to_{price_high}"
        session.get(url)
        response = session.get(url)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")

        ads_uls = soup.find_all("ul", {"class": "_1aad128c ec65250d"})

        if not save_html(soup, ads_uls):
            continue

        if len(ads_uls) == 0:
            sys.exit("No ads found, Try again later.")
        
        break

    new_ad_counter = 0
    new_ads = []

    listings = ads_uls[0].find_all("li", {"aria-label": "Listing"})

    for ad in listings:
        price_tag = ad.find("div", {"aria-label": "Price"})
        price = price_tag.get_text(strip=True) if price_tag else "N/A"

        date_tag = ad.find("span", {"aria-label": "Creation date"})
        creation_date = date_tag.get_text(strip=True) if date_tag else "N/A"

        location_tag = ad.find("span", {"aria-label": "Location"})
        location = location_tag.get_text(strip=True) if location_tag else "N/A"

        link_tag = ad.find("a", href=True)
        link = "https://www.olx.com.pk" + link_tag['href'] if link_tag else "N/A"
        
        title_tag = ad.find("h2")
        title = title_tag.get_text(strip=True) if title_tag else "N/A"

        featured_tag = ad.find("span", {"aria-label": "Featured"})

        delivery_buy_tag = ad.find("span", {"aria-label": "Delivery"})

        if featured_tag or link == "N/A" or delivery_buy_tag:
            continue

        creation_date1 = dateparser.parse(creation_date)
        time_period1 = dateparser.parse(time_period)

        if creation_date1 < time_period1:
            continue
        
        
        data = {
            'Date': date.today().isoformat(),
            'Title' : title,
            'Price' : price,
            'location' : location,
            'Created' : creation_date,
            'Link' : link
        }
        
        if listing_exists(data, "saved_listings.json", query):
            continue
        else:
            new_ad_counter += 1
            new_ads.append(data)

    new_listings(new_ads, "new_listings.json",query)        

    print(f"\nTotal new ads found for '{query}' on {date.today()}: {new_ad_counter}\nSaved in new_listings.json")


if __name__ == "__main__":
    main()