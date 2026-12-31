### pyclamGUI.py

Skrypt Pythona w postaci nakładki graficznej na ClamAV. Wykorzystuje bibliotekę Tkinter do budowy widżetów. Do uwierzytelnienia aplikacja korzysta z pkexec.
Mini projekt, na licencji Public Domain.
Najlepiej zainstalować w lokalnym systemie plików, poleceniem 'make'

Przed instalacją skryptu, sprawdź czy masz zainstalowane zalezności w systemie:

`cd dependencies`

`sudo ./install-dep.sh`

`cd ..`

* Dla Ubuntu:

`sudo make install`

* dla Fedory:

`sudo make install -f Makefile.fedora`


[Repozytorium na GitHub](https://github.com/ppietraszczyk/pyclamgui)

Udanych łowów !

Przemysław R. Pietraszczyk

PS. dla prawo kliku, aplikacja używa domyślnie, okrojonej wersji wpisów MIME w pliku desktop. 
Możesz jeśli chcesz, uzyskać dostęp do „wszystkich” plików w systemie. Wystarczy zamienić nazwy plików:

`cd desktop`

`mv pyclamGUI_contex_menu.desktop pyclamGUI_contex_menu_orig.desktop`

`mv pyclamGUI_contex_menu-FULL.desktop pyclamGUI_contex_menu.desktop`

`cd ..`
