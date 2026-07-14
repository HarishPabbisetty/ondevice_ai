import os

# Apple's bundled Python 3.9 ships an older Tk. It still works, but prints a
# deprecation notice before the UI opens. Users running a newer Python/Tk do
# not need this workaround.
os.environ.setdefault("TK_SILENCE_DEPRECATION", "1")

from edgeagent.ui import OfflineAgentApp


if __name__ == "__main__":
    OfflineAgentApp().run()
