import pymysql
from playwright.sync_api import sync_playwright, expect

def run():
    # Database connection
    print("Connecting to the database...")
    connection = pymysql.connect(host='localhost',
                                 user='root',
                                 password='',
                                 database='kayit',
                                 cursorclass=pymysql.cursors.DictCursor)
    print("Database connection successful.")

    try:
        with connection.cursor() as cursor:
            # Insert test data into sinif, okul, and bolum tables
            print("Inserting test data into sinif, okul, and bolum tables...")
            cursor.execute("INSERT INTO `sinif` (`name`) VALUES ('Test Sinif')")
            sinif_id = cursor.lastrowid
            cursor.execute("INSERT INTO `okul` (`name`) VALUES ('Test Okul')")
            okul_id = cursor.lastrowid
            cursor.execute("INSERT INTO `bolum` (`name`) VALUES ('Test Bolum')")
            bolum_id = cursor.lastrowid
            print("Test data inserted into sinif, okul, and bolum tables.")

            # Insert a test student
            print("Inserting test data...")
            sql = "INSERT INTO `ogrenci` (`adi`, `soyadi`, `tckimlik`, `telefon`, `sinif_id`, `okul_id`, `bolum_id`) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(sql, ('Test', 'Student', '12345678901', '5555555555', sinif_id, okul_id, bolum_id))
            print("Test data inserted.")
        connection.commit()
        print("Transaction committed.")

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto("http://localhost:8000")

            # Wait for the delete button to be visible
            page.wait_for_selector("a.btn-danger", timeout=60000)

            # Set up a dialog listener
            dialog_appeared = False
            def on_dialog(dialog):
                nonlocal dialog_appeared
                dialog_appeared = True
                assert dialog.message == "Bu öğrenciyi silmek istediğinizden emin misiniz?"
                dialog.dismiss()

            page.on("dialog", on_dialog)

            # Click the delete button for the test student
            page.click("a.btn-danger")

            # Assert that the dialog appeared
            assert dialog_appeared, "Confirmation dialog did not appear"

            # Take a screenshot
            page.screenshot(path="/home/jules/verification/verification.png")
            print("Screenshot saved to /home/jules/verification/verification.png")

            browser.close()

    finally:
        # Clean up the test data
        print("Cleaning up test data...")
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM `ogrenci` WHERE `tckimlik` = '12345678901'")
            cursor.execute("DELETE FROM `sinif` WHERE `name` = 'Test Sinif'")
            cursor.execute("DELETE FROM `okul` WHERE `name` = 'Test Okul'")
            cursor.execute("DELETE FROM `bolum` WHERE `name` = 'Test Bolum'")
        connection.commit()
        print("Test data cleaned up.")
        connection.close()
        print("Database connection closed.")

if __name__ == "__main__":
    run()
