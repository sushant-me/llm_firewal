import tkinter as tk
from tkinter import messagebox
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
import time

# Function to view Instagram profile
def view_profile(username, password):
    # Set up the WebDriver (ensure you have the appropriate driver installed, e.g., chromedriver)
    driver = webdriver.Chrome()

    try:
        # Open Instagram
        driver.get("https://www.instagram.com/accounts/login/")

        # Wait for the page to load
        time.sleep(2)

        # Find the username and password input fields and enter your credentials
        username_field = driver.find_element_by_name("username")
        password_field = driver.find_element_by_name("password")
        username_field.send_keys(username)
        password_field.send_keys(password)

        # Submit the login form
        password_field.send_keys(Keys.RETURN)

        # Wait for the login to complete
        time.sleep(5)

        # Navigate to the profile you want to view
        driver.get(f"https://www.instagram.com/{profile_entry.get()}/")

        # Wait for the page to load
        time.sleep(5)

        # Scroll down to load more content if needed
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)

        # Display the page source or extract specific data
        print(driver.page_source)

    except Exception as e:
        messagebox.showerror("Error", str(e))
    finally:
        # Close the browser
        driver.quit()

# Create the main window
root = tk.Tk()
root.title("Instagram Profile Viewer")

# Create and place widgets
tk.Label(root, text="Username:").grid(row=0, column=0, padx=10, pady=5)
username_entry = tk.Entry(root)
username_entry.grid(row=0, column=1, padx=10, pady=5)

tk.Label(root, text="Password:").grid(row=1, column=0, padx=10, pady=5)
password_entry = tk.Entry(root, show='*')
password_entry.grid(row=1, column=1, padx=10, pady=5)

tk.Label(root, text="Profile to View:").grid(row=2, column=0, padx=10, pady=5)
profile_entry = tk.Entry(root)
profile_entry.grid(row=2, column=1, padx=10, pady=5)

view_button = tk.Button(root, text="View Profile", command=lambda: view_profile(username_entry.get(), password_entry.get()))
view_button.grid(row=3, column=0, columnspan=2, pady=10)

# Run the application
root.mainloop()