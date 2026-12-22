# Моделювання ЛР3 на рушії Eucalyptus

Скрипти напряму викликають класи конвеєрів Eucalyptus 1.11 (`core.architecture.DynamicPL`,
`core.architecture.StaticPL`), тобто правила погруження і T/S/E ті самі, що в GUI.

Запуск з каталогу `Eucalyptus - Version 1.11/Full/Eucalyptus` (потрібна JRE 8 з `jjs`):

```
jjs -J-Dfile.encoding=UTF-8 -cp eucalyptus.jar <шлях>/sim/final.js -- <шлях>/sim
jjs -J-Dfile.encoding=UTF-8 -cp eucalyptus.jar <шлях>/sim/search_main.js -- <шлях>/sim 1
```

| Файл | Призначення |
|:--|:--|
| `plib.js` | побудова дерева задач і конвеєра, погруження, вивід комірок |
| `psearch.js` | пошук розкладу методом гілок і меж (K перших допустимих тактів для кожної задачі) |
| `search_main.js` | пошук для всіх 8 конфігурацій (аргумент — K) |
| `search_extra.js` | вихідний граф (ширина 3) і варіант із вагою «+» = 1 при 2 шарах |
| `search_nodeps.js`, `run4.js` | ті самі 8 операцій без залежностей (структурна межа конвеєра) |
| `final.js` | відтворення знайдених планів → `final.md` (стиснуті й повні часові діаграми, T, S, E) |
| `make_guide.py` | генерує `../eucalyptus_guide.md` (інструкція + плани погруження з `final.md`) |
| `disasm.py` | дизасемблер class-файлів (`python disasm.py eucalyptus.jar <клас>`) для перегляду логіки рушія |

Нумерація тактів у `final.md`: такт k відповідає комірці k−1 рушія; «Такт входу в шар 1» — це такт, у
який треба клікнути клітинку шару 1 у GUI.
