import pyautogui
import time
import datetime

pyautogui.FAILSAFE = True  # Enable fail-safe feature (move mouse to top-left corner to abort)
pyautogui.PAUSE = 0.5  # Set a pause of 0.5 seconds after each PyAutoGUI call

print('Step:1 - Open the Chrome browser and navigate to the weather website.')
time.sleep(1)
pyautogui.hotkey('command', 'space')  # Open Spotlight search (macOS)
time.sleep(.5)
pyautogui.write('firefox')  # Type 'safari' to search for the Safari browser
time.sleep(.5)
pyautogui.press('enter')  # Press Enter to open Chrome
time.sleep(1)

print('Step:2 - Navigate to the weather website.')
pyautogui.hotkey('command', 'T')  # Type the URL of the weather website
pyautogui.typewrite('https://weather.com/en-IN/in/telangana/hyderabad/locality/nampally-mandal/today')  # Replace with the actual weather website URL
pyautogui.press('enter')  # Press Enter to navigate to the website
time.sleep(5)  # Wait for the page to load

print('Step:3 - Copy the weather information from the website.')
pyautogui.hotkey('command', 'a', interval=0.2)  # Select all text on the page
time.sleep(0.5)
pyautogui.hotkey('command', 'c', interval=0.2)  # Copy the selected text
time.sleep(2)

print('Step:4 - Open a text editor to paste the weather information.')
pyautogui.hotkey('command', 'space')  # Open Spotlight search (macOS)
time.sleep(0.5)
pyautogui.typewrite('Notepad++++')  # Type 'Notepad++' to search for the Notepad++ application
time.sleep(0.5)
pyautogui.press('enter')  # Press Enter to open Notepad++
time.sleep(2)  # Wait for Notepad++ to open      
pyautogui.hotkey('command', 'n', interval=0.2)  # Create a new file
pyautogui.hotkey('command', 'v', interval=0.2)  # Paste the copied weather information

