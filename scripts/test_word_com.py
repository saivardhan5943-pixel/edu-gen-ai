import sys
try:
    import win32com.client
    word = win32com.client.Dispatch('Word.Application')
    word.Visible = False
    print("Word COM available! Version:", word.Version)
    word.Quit()
except Exception as e:
    print("Word COM not available or error:", e)
