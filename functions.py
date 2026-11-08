#Universal functions
import os
from ozon import get_product_from_url
from parser import get_data
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import json
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from pathlib import Path
import sys

print(sys.executable)

BASE_DIR = Path(__file__).resolve().parent
URLS_FILE = BASE_DIR / "urls.json"
DF_FILE = BASE_DIR / "products.xlsx"
PLOT_FOLDER = BASE_DIR / "plots"

#Sorting the URL's we put
def sorter_urls(url):
    wildberries_list = []
    ozon_list = []
    for x in url:
        if "ozon" in x:
            ozon_list.append(x)
        elif "wildberries" in x:
            wildberries_list.append(x)
    return ozon_list, wildberries_list

#Combine template_url and list of product_of_url together
def combine_url_list(url_api_template, end_part_list):
    url_list = []
    for x in end_part_list:
        url_list.append(url_api_template.format(x))
    return url_list

# Prompt part
def menu(url_list):
    print("\n     MENU")
    choose = input("1. Manual Run\n2. Add url\n3. Delete url\n4. Show all urls\n5. Settings\n6. Developer mode\n7. Exit (Press \"Enter\" or anything else except the numbers on top)\n\nEnter the number: ")
    if choose == "1":
        # 1 Manual Run
        parse(url_list)
        input("\n\nPress Enter to continue...")
        return None
    elif choose == "2":
        # 2 Add url
        while True:
            show_all_urls()
            name = input("\nEnter a name for your url (or 0 to exit): ")
            if name != "0":
                url = input("Enter an url: ")
                add_url(url, name)
            else:
                break
        return None
    elif choose == "3":
        # 3 Del url
        show_all_urls()
        while True:
            i = input("\n\nEnter the index of url that you want to delete (0 to exit): ")
            if int(i) != 0:
                delete_url(int(i))
            else:
                break
        return None
    elif choose == "4":
        # 4 Show urls
        show_all_urls()
        input("\n\nPress Enter to continue...")
        return None
    elif choose == "5":
        # 5 Settings
        print("On it, dev is lazyy...")
        input("\n\nPress Enter to continue...")
        return None
    elif choose == "6":
        # 6 Developer mode (find a new path for prices or whatever in JSON and save it)
        print("On it, dev is lazyy...")
        input("\n\nPress Enter to continue...")
        return None
    return True

def parse(url_list):
    oz_url_api_template = 'https://www.ozon.ru/api/composer-api.bx/page/json/v2?url={}'
    ozon_url_list, wildberries_url_list = sorter_urls(url_list)
    url_product_list = get_product_from_url(ozon_url_list)
    ozon_url_list = combine_url_list(oz_url_api_template, url_product_list)
    url_list.clear()
    url_list = wildberries_url_list + ozon_url_list
    products_list = get_data(url_list)
    make_general_df(products_list)
    return

#load urls from json to list
def load_urls():
    if os.path.exists(URLS_FILE):
        with open(URLS_FILE) as file:
            urls_list = []
            urls_json = file.read()
            urls_dict = json.loads(urls_json)
            for key, value in urls_dict.items():
                urls_list.append(key)
            return urls_list
    else:
        print("The file does not exist")
        return None

def add_url(url, name): #name shouldn't have lenght more than 60-75 characters
    if "https://www" not in url:
        print("Incorrect URL\nExample: \"https://www.ozon.ru...\"")
        return
    if os.path.exists(URLS_FILE):
        with open(URLS_FILE) as file:
            urls_json = file.read()
            urls_dict = json.loads(urls_json)
            urls_list = []
            names_list = []
            for key, value in urls_dict.items():
                urls_list.append(key)
                names_list.append(value[0])
            if url in urls_list:
                print("The url already is in the list")
                return
            elif name in names_list:
                print("The name already exists. Try different name")
                return
            urls_dict.update({url: [name]})
            print("\nPRODUCT ADDED\n-------------\nNAME: ", name, "\nURL ADDED: ", url)
            with open(URLS_FILE, "w") as file:
                file.write(json.dumps(urls_dict))
    else:
        print("The file does not exist")
        return

def delete_url(number):
    i = 0
    ifEmpty = []
    if not str(number).isdigit():
        print("Your enter is not a correct number")
        return
    if os.path.exists(URLS_FILE):
        with open(URLS_FILE) as file:
            urls_json = file.read()
            urls_dict = json.loads(urls_json)
            if len(urls_dict) <= 0:
                print("The list is empty OR\nYour wrote a negative number")
                urls_dict.update({"": ifEmpty})
                with open(URLS_FILE, "w") as file:
                    file.write(json.dumps(urls_dict))
                return
            elif number > len(urls_dict):
                print("Your number is out of the list range")
                return
            for key, value in urls_dict.items():
                remove_url = key
                remove_name_sku_list = value
                i += 1
                if i == number:
                    print("REMOVED: ", i, remove_name_sku_list[0], " - ", remove_url)
                    del urls_dict[remove_url]
                    break
            with open(URLS_FILE, "w") as file:
                file.write(json.dumps(urls_dict))
                print("LENGTH OF URL LIST : ",len(urls_dict))
    else:
        print("The file does not exist")
        return

def show_all_urls():
    i = 1
    end_list = 0
    max_len = 0
    lenght = []
    urls_list = []
    names_list = []
    if os.path.exists(URLS_FILE):
        with open(URLS_FILE) as file:
            urls_json = file.read()
            urls_dict = json.loads(urls_json)
            for key, value in urls_dict.items():
                urls_list.append(key)
                names_list.append(value[0])
            if len(urls_list) <= 0:
                print("There is no url list to show")
                return
            for name in names_list:
                lenght.append(len(name))
                end_list += 1
                if end_list == len(names_list):
                    max_len = max(lenght)
                    min_len = min(lenght)
                    break
            count_of_spaces = int((max_len - min_len) // 2)
            print("\n|INDEX|", '=' * (count_of_spaces + 6), "|NAME|", '=' * (count_of_spaces + 8), "|URL|")
            for url, name, name_len in zip(urls_list, names_list, lenght):
                count_of_spaces = (max_len - name_len)
                print("  ", i, " |", name, '.' * count_of_spaces , "|", url , "|")
                i += 1
                if i == len(urls_list) + 1:
                    break
    else:
        print("The file does not exist")
        return

#PANDAS
def make_general_df(products_list):
    df_old = pd.read_excel(DF_FILE)
    df_new = pd.DataFrame(products_list)
    df = pd.concat([df_old, df_new], ignore_index=True)

    df["date"] = pd.to_datetime(df["date"])

    df = df.astype({
        "product_id": "string",
        "marketplace": "string",
        "name": "string",
        "availability": "string",
        "price_with_bank": "int",
        "price_without_bank": "int",
        "discount": "float64",
        "original_price": "int",
        "dest": "string",
        "brand": "string",
        "supplier": "string",
        "supplierRating": "string",
    })

    df.to_excel(DF_FILE, index=False)
    return

def make_daily_report():
    df = pd.read_excel(DF_FILE)
    html, image_paths = daily_analys(df)
    send_email(html, image_paths)

def min_max_price():
    min_max_dict = {}
    df = pd.read_excel(DF_FILE)
    df_price = df.groupby('product_id')['price_with_bank'].agg(price_min='min', price_max='max')
    for product_id, row in df_price.iterrows():
        min_max_dict.update({product_id: f"<b>MIN:</b> {round(row['price_min'])} <b>MAX:</b> {round(row['price_max'])}"})
    return min_max_dict

def daily_analys(df):
    with open(URLS_FILE) as file:
        url_dict = json.load(file)
    min_max_dict = min_max_price()
    df = df.sort_values(['product_id', 'date'])
    today = datetime.now().date()
    yesterday = today - pd.Timedelta(days=1)
    df['previous_price'] = df.groupby('product_id')['price_with_bank'].shift(1)
    df['previous_date'] = df.groupby('product_id')['date'].shift(1)
    df_daily = df[(df['date'].dt.date >= yesterday) & (df['date'].dt.date <= today)]
    df_daily['changed'] = df['price_with_bank'] != df['previous_price']
    changes = df_daily[df_daily['changed'] & df_daily['previous_price'].notna()]
    html = ""
    image_paths = []
    i = 1

    for product_id, group in changes.groupby('product_id'):
        min_max = min_max_dict[product_id]
        product_name = group['name'].iloc[0]
        product_name = product_name[:50]
        tick_dates = group['date']

        ax = group.plot(x='date', y='price_with_bank', grid=True, linestyle='-', marker='o', figsize=(8, 4),
                        color='green', markerfacecolor='red', markeredgecolor='red', markersize=5)
        ax.set_xticks(tick_dates)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b. %H:%M'))
        ax.set_xticks(tick_dates)
        midnight = pd.Timestamp(today)
        ax.set_facecolor('lightblue')
        ax.axvspan(midnight, midnight + pd.Timedelta(days=1), facecolor='white')
        ax.margins(x=0.05)
        plot_path = PLOT_FOLDER / f"plot_{product_id}.png"
        cid = f"plot_{product_id}"
        image_paths.append((plot_path, cid))

        for _, row in group.iterrows():
            difference = row['price_with_bank'] - row['previous_price']
            if difference > 0:
                price_color = "red"
            elif difference < 0:
                price_color = "green"
            else:
                price_color = "black"
            ax.annotate(f'{difference:+.0f}',
                        (row['date'], row['price_with_bank']),
                        xytext=(9, 5),
                        textcoords='offset points',
                        color=price_color,
                        ha='left',
                        va='center',
                        fontsize=8
                        )
        for key, value in url_dict.items():
            if str(product_id) in value:
                html += (
                    '<div style="text-align: center; font-size: 16px;">'
                    f'<b>#{i} Product:</b> <a href="{key}">{product_id}</a><br>'
                    f'<b>Product Name:</b> {product_name}<br>'
                    f'<b>Name:</b> {value[0]}<br>'
                    f'{min_max}<br><br>'
                    f'<img src="cid:{cid}">'
                    '</div>'
                )
                i += 1
        ax.figure.savefig(plot_path, bbox_inches='tight')
    return html, image_paths

def make_weekly_report():
    df = pd.read_excel(DF_FILE)
    html, image_paths = weekly_analys(df)
    send_email(html, image_paths)

def weekly_analys(df):
    with open(URLS_FILE) as file:
        url_dict = json.load(file)
    min_max_dict = min_max_price()
    start_date = datetime.now() - pd.Timedelta(days=7)
    df['previous_price'] = df.groupby('product_id')['price_with_bank'].shift(1)
    df_week = df[df['date'] > start_date]
    image_paths = []
    html = ""
    i = 1

    for product_id, group in df_week.groupby('product_id'):
        min_max = min_max_dict[product_id]
        product_name = group['name'].iloc[0]
        product_name = product_name[:50]
        tick_dates = group['date']

        ax = group.plot(x='date', y='price_with_bank', grid=True, linestyle='-', marker='o', figsize=(8, 4),
                        color='green', markerfacecolor='red', markeredgecolor='red', markersize=5)
        ax.set_xticks(tick_dates)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%d %b. %H:%M'))
        plot_path = PLOT_FOLDER / f"plot_{product_id}.png"
        cid = f"plot_{product_id}"
        image_paths.append((plot_path, cid))

        for _, row in group.iterrows():
            difference = row['price_with_bank'] - row['previous_price']
            if pd.isna(row['previous_price']):
                continue
            if difference > 0:
                price_color = "red"
            elif difference < 0:
                price_color = "green"
            else:
                price_color = "black"
            ax.annotate(f'{difference:+.0f}',
                        (row['date'], row['price_with_bank']),
                        xytext=(22, 8),
                        textcoords='offset points',
                        color=price_color,
                        ha='left',
                        va='center',
                        fontsize=8
                        )

        for key, value in url_dict.items():
            if str(product_id) in value:
                html += (
                    '<div style="text-align: center; font-size: 16px;">'
                    f'<b>#{i} Product:</b> <a href="{key}">{product_id}</a><br>'
                    f'<b>Product Name:</b> {product_name}<br>'
                    f'<b>Name:</b> {value[0]}<br>'
                    f'{min_max}<br><br>'
                    f'<img src="cid:{cid}">'
                    '</div>'
                )
                i += 1
        ax.figure.savefig(plot_path, bbox_inches='tight')
    return html, image_paths

def send_email(html, image_paths):
    sender = "roman.rpsc@gmail.com"
    password = "hlwl tvtn csjj kyvl" #HIDE IT!!!
    recipient = "andrey.rpsc@gmail.com"

    message = MIMEMultipart('related')

    message['From'] = sender
    message['To'] = recipient

    message.attach(MIMEText(html, 'html', 'utf-8'))

    if datetime.now().weekday() == 5:
        message['Subject'] = 'WEEK REPORT'
    else:
        message['Subject'] = 'DAILY REPORT'

    for image_path, cid in image_paths:
        with open(image_path, 'rb') as file:
            image = MIMEImage(file.read())

        image.add_header(
            'Content-ID',
            f'<{cid}>'
        )
        image.add_header(
            'Content-Disposition',
            'inline',
            filename=image_path.name
        )
        message.attach(image)

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login(sender, password)
        server.send_message(message)
