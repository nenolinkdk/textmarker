import sys

def smoke_test():
    from PySide6.QtCore import QObject
    from PySide6.QtWidgets import QApplication
    from textmarker.ui.launcher import Launcher
    app=QApplication([])
    window=Launcher()
    window.show()
    app.processEvents()
    if not isinstance(QObject(), QObject) or window.windowTitle() == '':
        raise RuntimeError('Qt smoke test could not create the main window')
    print('QtCore OK; QtWidgets OK; main window OK', flush=True)
    window.close()
    app.processEvents()
    app.quit()

if __name__=='__main__':
    if '--smoke-test' in sys.argv:
        smoke_test()
    else:
        from textmarker.ui.launcher import main
        main()
