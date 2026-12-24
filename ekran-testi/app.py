import sys, webview
webview.settings['REMOTE_DEBUGGING_PORT'] = 9333
webview.create_window('ekran', 'http://localhost:8756/', width=900, height=640)
webview.start(gui='edgechromium', private_mode=True)
