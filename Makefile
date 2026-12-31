
prefix=/usr/local

all:

install:
	mkdir -pm 0755 $(prefix)/bin
	mkdir -pm 0755 $(prefix)/share/pyclamgui
	mkdir -pm 0755 /usr/share/applications
	install -m 0755 pyclamGUI.py $(prefix)/bin
	install -m 0755 pyclamGUI.sh $(prefix)/bin
	install -m 0644 icon/icon.png $(prefix)/share/pyclamgui
	install -m 0644 desktop/pyclamGUI.desktop /usr/share/applications
	install -m 0644 desktop/pyclamGUI_contex_menu.desktop /usr/share/applications
	update-desktop-database /usr/share/applications/
uninstall:
	rm $(prefix)/bin/pyclamGUI.py
	rm $(prefix)/bin/pyclamGUI.sh
	rm -r $(prefix)/share/pyclamgui
	rm /usr/share/applications/pyclamGUI.desktop
	rm /usr/share/applications/pyclamGUI_contex_menu.desktop
	update-desktop-database /usr/share/applications/
.PHONY: all install uninstall
