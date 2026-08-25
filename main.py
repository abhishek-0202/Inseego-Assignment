import time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
)

# CONFIGURATION


URL = "https://www.cleartrip.com/flights"

FROM_AIRPORT = "BLR"
TO_AIRPORT = "DEL"

DEPARTURE_DATE = "August 27, 2026"
RETURN_DATE = "September 5, 2026"



# DRIVER

def create_driver():

    options = Options()

    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-blink-features=AutomationControlled")

    driver = webdriver.Chrome(options=options)

    driver.set_page_load_timeout(60)

    return driver



# GENERIC HELPERS


def safe_click(driver, element):

    try:
        driver.execute_script(
            """
            arguments[0].scrollIntoView({
                block: 'center',
                inline: 'center'
            });
            """,
            element
        )

        time.sleep(0.5)

        element.click()

    except (
        ElementClickInterceptedException,
        StaleElementReferenceException
    ):

        try:
            driver.execute_script(
                "arguments[0].click();",
                element
            )

        except Exception:

            raise


def visible_elements(driver, xpath):

    elements = driver.find_elements(By.XPATH, xpath)

    return [
        element
        for element in elements
        if element.is_displayed()
    ]


def wait_for_page(driver):

    wait = WebDriverWait(driver, 30)

    wait.until(
        lambda d: d.execute_script(
            "return document.readyState"
        ) == "complete"
    )

    time.sleep(3)

    return wait


def select_from_airport(driver, wait):

    print("Finding From field...")

    # Try several possible Cleartrip input selectors
    selectors = [
        "//input[contains(@placeholder,'Where from')]",
        "//input[contains(@placeholder,'departure')]",
        "//input[contains(@placeholder,'From')]",
        "//input[contains(@aria-label,'From')]",
        "//input[contains(@name,'from')]",
    ]

    from_field = None

    for selector in selectors:

        try:

            elements = visible_elements(
                driver,
                selector
            )

            if elements:

                from_field = elements[0]
                break

        except Exception:
            pass

    if from_field is None:

        raise Exception(
            "Could not find From airport field"
        )

    print("From field found successfully")

    safe_click(driver, from_field)

    time.sleep(0.5)

    from_field.send_keys(Keys.CONTROL, "a")
    from_field.send_keys(FROM_AIRPORT)

    print(f"{FROM_AIRPORT} entered successfully")

    time.sleep(2)


    suggestion_xpath = (
        "//*["
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'BENGALURU'"
        ")"
        "and "
        "("
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'KEMPEGOWDA'"
        ")"
        "or "
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'BLR'"
        ")"
        ")"
        "]"
    )

    try:

        suggestion = wait.until(
            lambda d: next(
                iter(
                    visible_elements(
                        d,
                        suggestion_xpath
                    )
                ),
                None
            )
        )

    except TimeoutException:

        raise Exception(
            "BLR airport suggestion was not found"
        )


    print("BLR airport suggestion found")

    safe_click(driver, suggestion)

    time.sleep(1)

    print("BLR airport selected successfully")



def select_to_airport(driver, wait):

    print("Finding To field...")

    selectors = [
        "//input[contains(@placeholder,'Where to')]",
        "//input[contains(@placeholder,'arrival')]",
        "//input[contains(@placeholder,'To')]",
        "//input[contains(@aria-label,'To')]",
        "//input[contains(@name,'to')]",
    ]

    to_field = None

    for selector in selectors:

        try:

            elements = visible_elements(
                driver,
                selector
            )

            if elements:

                to_field = elements[0]
                break

        except Exception:
            pass

    if to_field is None:


        inputs = visible_elements(
            driver,
            "//input"
        )

        if len(inputs) >= 2:

            to_field = inputs[1]

    if to_field is None:

        raise Exception(
            "Could not find To airport field"
        )


    print("To field found successfully")

    safe_click(driver, to_field)

    time.sleep(0.5)

    to_field.send_keys(Keys.CONTROL, "a")
    to_field.send_keys(TO_AIRPORT)

    print(f"{TO_AIRPORT} entered successfully")

    time.sleep(2)



    suggestion_xpath = (
        "//*["
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'NEW DELHI'"
        ")"
        "and "
        "("
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'INDIRA GANDHI'"
        ")"
        "or "
        "contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'DEL'"
        ")"
        ")"
        "]"
    )

    try:

        suggestion = wait.until(
            lambda d: next(
                iter(
                    visible_elements(
                        d,
                        suggestion_xpath
                    )
                ),
                None
            )
        )

    except TimeoutException:

        raise Exception(
            "DEL airport suggestion was not found"
        )


    print("DEL airport suggestion found")

    safe_click(driver, suggestion)

    time.sleep(1)

    print("DEL airport selected successfully")


def get_date_fields(driver):

    xpath = (
        "//div[@data-testid='dateSelectOnward']"
        " | "
        "//div[@data-testid='dateSelectReturn']"
    )

    elements = visible_elements(
        driver,
        xpath
    )

    return elements



def open_departure_calendar(driver, wait):

    print("Finding departure date field...")

    selectors = [
        "//div[@data-testid='dateSelectOnward']",
        "//div[contains(@class,'homeCalender')]"
        "//div[contains(text(),'Aug')]",
        "//div[contains(text(),'Thu, Aug 27')]",
    ]

    field = None

    for selector in selectors:

        try:

            elements = visible_elements(
                driver,
                selector
            )

            if elements:

                field = elements[0]
                break

        except Exception:
            pass

    if field is None:

        raise Exception(
            "Departure date field not found"
        )

    print("Departure date field found")

    safe_click(driver, field)

    time.sleep(1)

    print("Departure date calendar opened")



def open_return_calendar(driver, wait):

    print("Finding return date field...")

    selectors = [
        "//div[@data-testid='dateSelectReturn']",
        "//div[contains(text(),'Return')]",
        "//div[contains(text(),'Sep 5')]",
    ]

    field = None

    for selector in selectors:

        try:

            elements = visible_elements(
                driver,
                selector
            )

            if elements:

                field = elements[0]
                break

        except Exception:
            pass

    if field is None:

        raise Exception(
            "Return date field not found"
        )

    print("Return date field found")

    safe_click(driver, field)

    time.sleep(1)

    print("Return date calendar opened")



def select_departure_date(driver, wait):

    open_departure_calendar(
        driver,
        wait
    )

    target_day = "27"


    xpath = (
        "//div[contains(@class,'homeCalender')]"
        "//*[normalize-space(text())='27']"
    )

    try:

        days = wait.until(
            lambda d: visible_elements(
                d,
                xpath
            )
        )

        if not days:

            raise TimeoutException()

        safe_click(
            driver,
            days[0]
        )

    except TimeoutException:

       

        xpath = (
            "//*[normalize-space(text())='27']"
        )

        days = visible_elements(
            driver,
            xpath
        )

        if not days:

            raise Exception(
                "Departure day 27 not found"
            )

        safe_click(
            driver,
            days[0]
        )

    time.sleep(1)

    print(
        "Departure date selected: "
        "August 27, 2026"
    )


def select_return_date(driver, wait):

    open_return_calendar(
        driver,
        wait
    )

    time.sleep(1)



    print("Looking for September 2026 calendar...")

    september_xpath = (
        "//*[contains("
        "translate(normalize-space(.),"
        "'abcdefghijklmnopqrstuvwxyz',"
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
        "),"
        "'SEPTEMBER'"
        ")"
        "]"
    )

    september_elements = visible_elements(
        driver,
        september_xpath
    )


    selected = False

    for heading in september_elements:

        try:

            container = heading.find_element(
                By.XPATH,
                "./ancestor::*["
                "self::div"
                "][.//"
                "*[normalize-space(text())='5']"
                "][1]"
            )

            day_elements = container.find_elements(
                By.XPATH,
                ".//*[normalize-space(text())='5']"
            )

            visible_days = [
                d for d in day_elements
                if d.is_displayed()
            ]

            if visible_days:

          

                day = visible_days[-1]

                safe_click(
                    driver,
                    day
                )

                selected = True
                break

        except Exception:
            continue


    if not selected:

        date_xpath = (
            "//*[normalize-space(text())='5']"
        )

        all_fives = visible_elements(
            driver,
            date_xpath
        )

        print(
            "Visible date-5 elements found:",
            len(all_fives)
        )


        for day in all_fives:

            try:

                parent_text = day.find_element(
                    By.XPATH,
                    "./ancestor::div[1]"
                ).text

                grandparent_text = day.find_element(
                    By.XPATH,
                    "./ancestor::div[2]"
                ).text

                surrounding_text = (
                    parent_text
                    + " "
                    + grandparent_text
                ).lower()

                if "sep" in surrounding_text:

                    safe_click(
                        driver,
                        day
                    )

                    selected = True
                    break

            except Exception:
                continue



    if not selected:

        all_fives = visible_elements(
            driver,
            "//*[normalize-space(text())='5']"
        )

        if len(all_fives) >= 2:


            safe_click(
                driver,
                all_fives[-1]
            )

            selected = True


    if not selected:

        raise Exception(
            "Could not reliably select "
            "September 5, 2026"
        )


    time.sleep(1)

    print(
        "Return date selected: "
        "September 5, 2026"
    )



def verify_dates(driver, wait):

    time.sleep(1)

    page_text = driver.find_element(
        By.TAG_NAME,
        "body"
    ).text

    departure_ok = (
        "Thu, Aug 27" in page_text
    )

    return_ok = (
        "Sep 5" in page_text
    )

    if departure_ok:

        print(
            "Departure date verified: "
            "August 27, 2026"
        )

    else:

        print(
            "WARNING: Departure date "
            "could not be verified"
        )


    if return_ok:

        print(
            "Return date verified: "
            "September 5, 2026"
        )

    else:

        print(
            "WARNING: Return date "
            "could not be verified"
        )



def verify_airports(driver):

    time.sleep(1)


    inputs = visible_elements(
        driver,
        "//input"
    )

    values = []

    for element in inputs:

        try:

            value = element.get_attribute(
                "value"
            )

            if value:
                values.append(value.strip())

        except Exception:
            pass


    print(
        "Visible input values:",
        values
    )


    blr_found = any(
        "BLR" in value.upper()
        or "BENGALURU" in value.upper()
        for value in values
    )

    del_found = any(
        "DEL" in value.upper()
        or "DELHI" in value.upper()
        for value in values
    )


    if blr_found:

        print(
            "BLR airport value verified"
        )

    else:

        print(
            "WARNING: BLR value "
            "could not be verified"
        )


    if del_found:

        print(
            "DEL airport value verified"
        )

    else:

        print(
            "WARNING: DEL value "
            "could not be verified"
        )



def click_search_flights(driver, wait):

    print(
        "Finding Search Flights button..."
    )



    xpath = (
        "//button["
        ".//*[normalize-space("
        "text())='Search Flights']"
        "]"
    )


    try:

        button = wait.until(
            lambda d: next(
                iter(
                    visible_elements(
                        d,
                        xpath
                    )
                ),
                None
            )
        )

    except TimeoutException:

    

        buttons = visible_elements(
            driver,
            "//button"
        )

        button = None

        for b in buttons:

            try:

                if "Search Flights" in b.text:

                    button = b
                    break

            except Exception:
                pass


    if button is None:

        raise Exception(
            "Search Flights button not found"
        )


    print(
        "Search Flights button found"
    )


    safe_click(
        driver,
        button
    )


    print(
        "Search Flights clicked successfully"
    )


    time.sleep(5)

    print(
        "Flight search completed"
    )


def main():

    driver = create_driver()

    wait = WebDriverWait(
        driver,
        30
    )

    try:

        driver.get(URL)

        wait_for_page(driver)

        print(
            "Cleartrip opened successfully"
        )

        select_from_airport(
            driver,
            wait
        )

        select_to_airport(
            driver,
            wait
        )



        select_departure_date(
            driver,
            wait
        )

        select_return_date(
            driver,
            wait
        )


        verify_dates(
            driver,
            wait
        )

        verify_airports(
            driver
        )


        click_search_flights(
            driver,
            wait
        )


        print(
            "Flight search completed successfully"
        )


        input(
            "Press Enter to close the browser..."
        )


    except Exception as e:

        print()
        print("=" * 60)
        print("ERROR:")
        print(type(e).__name__)
        print("MESSAGE:")
        print(str(e))
        print("=" * 60)


        input(
            "Press Enter to close the browser..."
        )


    finally:

        driver.quit()


if __name__ == "__main__":

    main()
