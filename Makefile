
prefix=/usr/local

all:

install:
	mkdir -pm 0755 $(prefix)/bin
	mkdir -pm 0755 /usr/share/applications
	install -m 0755 pyclamGUI.py $(prefix)/bin
	install -m 0644 pyclamGUI.desktop /usr/share/applications
uninstall:
	rm $(prefix)/bin/pyclamGUI.py
	rm /usr/share/applications/pyclamGUI.desktop
.PHONY: all install uninstall
