#MAIN

from functions import menu, make_daily_report, make_weekly_report, parse
from functions import load_urls
import sys
from datetime import datetime



def main():
    with open("scheduler_test.txt", "w") as file:
        file.write(str(datetime.now()) + " " + str(sys.argv) + "\n")
    url_list = load_urls()
    if "--auto-1455" in sys.argv:
        print("Automatic Start\nReport Time")
        parse(url_list)
        if datetime.now().weekday() == 5:
            make_weekly_report()
        else:
            make_daily_report()
    elif "--auto" in sys.argv:
        print("Automatic start")
        parse(url_list)
    else:
        print("Manual start\n------------")
        while True:
            is_finish = menu(url_list)
            if is_finish:
                break

if __name__ == '__main__':
    main()








