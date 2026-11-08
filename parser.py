
from wildberries import find_wb_product
from ozon import find_oz_product
import requests
import websocket
import time
import json
from selenium import webdriver
from bs4 import BeautifulSoup
from pathlib import Path
import win32service
import win32con
import win32process
import win32api


BASE_DIR = Path(__file__).resolve().parent
URLS_FILE = BASE_DIR / "urls.json"
TARGETS_FILE = BASE_DIR / "targets.json"
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE_PATH = r"C:\Users\User\wb_chrome_profile"
PORT = 9222

#Getting Data
def start_debug_port():
    target = None

    desktop_name = "ParserDesktop"
    desktop = win32service.CreateDesktop(
        desktop_name,
        0,
        win32con.GENERIC_ALL,
        None
    )

    startup = win32process.STARTUPINFO()
    startup.lpDesktop = desktop_name

    command = (
        f'"{CHROME_PATH}" '
        f'--remote-debugging-port={PORT} '
        f'--remote-allow-origins=http://127.0.0.1:{PORT} '
        f'--user-data-dir="{PROFILE_PATH}" '
        f'https://www.ozon.ru/'
    )

    process_handle, thread_handle, pid, tid = win32process.CreateProcess(
        None,
        command,
        None,
        None,
        False,
        0,
        None,
        None,
        startup
    )
    print("CHROME PROCESS CREATED")
    print(pid)

    start_time = time.time()
    while True:
        try:
            print("WAITING FOR 9222")
            r = requests.get("http://127.0.0.1:9222")
            if r.status_code == 200:
                break
        except requests.exceptions.ConnectionError:
            time.sleep(0.5)
            print("9222 is not ready")
            time.sleep(0.5)
        if time.time() - start_time >= 10:
            print("Couldn't start a browser")
            return None

    options = webdriver.ChromeOptions()
    options.debugger_address = f"127.0.0.1:{PORT}"
    driver = webdriver.Chrome(options=options)
    driver.get("https://www.wildberries.ru/")

    # find our wb page in the "target" statement
    start_time = time.time()
    while True:
        try:
            tabs = requests.get("http://127.0.0.1:9222/json").json()
            target = None
            for tab in tabs:
                if tab["type"] == "page" and "https://www.wildberries.ru/" in tab["url"]:
                    target = tab
                    break
            if target is not None:
                break
        except ConnectionError:
            pass

        if time.time() - start_time >= 10:
            print("The main WB page has not been found")
            break

        time.sleep(0.5)

    ws_url = target["webSocketDebuggerUrl"]
    ws = websocket.create_connection(ws_url)
    ws.send(json.dumps({
        "id": 1,
        "method": "Network.enable"
    }))

    # block useless heavy data
    ws.send(json.dumps({
        "id": 2,
        "method": "Network.setBlockedURLs",
        "params": {
            "urls": [
                "*.jpg",
                "*.jpeg",
                "*.png",
                "*.webp",
                "*.gif",
                "*.svg",
                "*.woff",
                "*.woff2",
                "*.ttf",
                "*.otf",
                "*.mp4",
                "*.webm"
            ]
        }
    }))
    return desktop, process_handle, thread_handle, driver, ws, pid

def smart_timer(ws, target_url, timeout):
    end_time = time.time() + timeout
    request_id = 0
    while True:
        if time.time() >= end_time:
            print("Couldn't get the request_id")
            break
        try:
            message = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            continue
        method = message.get("method")
        if method != "Network.responseReceived":
            continue
        response = message["params"]["response"]
        response_url = response["url"]
        if target_url not in response_url:
            continue
        request_id = message["params"]["requestId"]
        break
    return request_id

def get_response_body(ws, request_id, timeout):
    print("\033[93mGETTING RESPONSE BODY\033[0m")
    end_time = time.time() + timeout
    data = ''
    ws.send(json.dumps({
        "id": 3,
        "method": "Network.getResponseBody",
        "params": {
            "requestId": request_id
        }
    }))
    while True:
        if time.time() >= end_time:
            print(f"Couldn't get the json body: {request_id}")
            break
        try:
            body_message = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            continue
        if body_message.get("id") != 3:
            continue
        if "error" in body_message:
            continue
        if "result" not in body_message:
            continue
        time.sleep(3)
        body = body_message["result"]["body"]
        data = json.loads(body)
        print("\033[32mGOT DATA\033[0m")
        break
    return data

def get_soup(ws, target, timeout):
    print("\033[93mGETTING SOUP\033[0m")
    end_time = time.time() + timeout
    soup = ''
    if time.time() >= end_time:
        print("Couldn't get the html")
        return None
    ws.send(json.dumps({
        "id": 4,
        "method": "Runtime.evaluate",
        "params": {
            "expression": "document.documentElement.outerHTML",
            "returnByValue": True
        }
    }))
    while True:
        try:
            html_resp = json.loads(ws.recv())
        except websocket.WebSocketTimeoutException:
            continue
        if html_resp.get("id") != 4:
            continue
        if "result" not in html_resp:
            continue
        if "antibot" in html_resp:
            continue
        html = html_resp["result"]["result"]["value"]
        for item in target:
            if item not in html:
                continue
            else:
                break
        soup = BeautifulSoup(html, "html.parser")
        print("\033[32mGOT SOUP\033[0m")
        break
    return soup

def close(desktop, process_handle, thread_handle, driver, ws, pid):
    if ws is not None:
        ws.close()
        print("\nWebSocket closed")
    if driver is not None:
        driver.quit()
        print("Driver closed")
    if desktop is not None:
        desktop.CloseDesktop()
        print("Desktop closed")
    if pid is not None:
        handle = win32api.OpenProcess(
            win32con.PROCESS_TERMINATE,
            False,
            pid
        )
        win32process.TerminateProcess(handle, 0)
        win32api.CloseHandle(handle)
        """win32process.TerminateProcess(process_handle, 0)
        win32api.CloseHandle(process_handle)
        win32api.CloseHandle(thread_handle)"""
        print("Process_handle closed\nThread_handle closed")
    return

def get_product(driver, ws, url_list):
    print("Getting product - STARTED")
    products_list = []
    write = False
    ws.settimeout(1)
    with open(TARGETS_FILE) as file:
        targets = json.load(file)
    with open(URLS_FILE) as file:
        urls_dict = json.load(file)
    for url in url_list:
        if "wildberries" in url:
            driver.get(url)
            print("WILDBERRIES URL:", url)
            request_id = smart_timer(ws, "/__internal/u-card/cards/v4/detail", timeout=10)
            print("REQUEST_ID : ", request_id)
            wb_targets = targets['Wildberries']
            json_data = get_response_body(ws, request_id, timeout=10)
            soup = get_soup(ws, wb_targets['price_with_bank'], timeout=10)
            product, sku = find_wb_product(json_data, soup, wb_targets)
            if product is not None:
                print("WB PRODUCT - \033[32mSUCCESS\033[0m")
                products_list.append(product)
                urls_dict[url].append(sku)
            else:
                print("WB PRODUCT - \033[93mNONE\033[0m")
        elif "ozon" in url:
            driver.get("https://www.ozon.ru")
            driver.get(url)
            print("OZON URL:", url)
            oz_targets = targets['Ozon']
            soup = get_soup(ws, oz_targets['target'], timeout=10)
            #print(repr(soup.text[:1000]))
            if soup is not None:
                data = soup.find('pre')
                if data is not None:
                    json_data = json.loads(data.text)
                    product, sku = find_oz_product(json_data, oz_targets)
                    if product is not None:
                        print("OZON PRODUCT - \033[32mSUCCESS\033[0m")
                        url = 'https://www.ozon.ru' + url[57:]
                        products_list.append(product)
                        if urls_dict[url][1] is None:
                            urls_dict[url].append(sku)
                            write = True
                    else:
                        print("OZON PRODUCT - \033[93mNONE\033[0m")
                else:
                    print("OZON DATA - \033[93mNONE\033[0m")
            else:
                print("OZON SOUP - \033[93mNONE\033[0m")
        else:
            break
    if write:
        with open(URLS_FILE, "w") as file:
            file.write(json.dumps(urls_dict))
    return products_list

def get_data(urls_list):
    desktop = None
    process_handle = None
    thread_handle = None
    driver = None
    ws = None
    pid = None
    try:
        desktop, process_handle, thread_handle, driver, ws, pid = start_debug_port()
        products_list = get_product(driver, ws, urls_list)
    finally:
        close(desktop, process_handle, thread_handle, driver, ws, pid)
    return products_list
