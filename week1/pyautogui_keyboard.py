import pyautogui
import time
import pyscreeze

pyautogui.typewrite('Hello, Hyderabad!', interval=0.1)  # Type 'Hello, Hyderabad!' with a 0.1 second delay between each character

'''
#hot keys 
#pyautogui.hotkey('cmd', 'c')  # Press Cmd+C to copy selected text
#pyautogui.hotkey('cmd', 'v')  # Press Cmd+V to paste copied text

#pyautogui.hotkey('enter')  # Press Enter key
#pyautogui.hotkey('shift')  # Press Shift+Tab to move focus to the previous field
'''
screenshot = pyautogui.screenshot()
screenshot.save('pyautooperations.png')  # Save the screenshot as 'screenshot.png'