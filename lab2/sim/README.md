# Моделювання ЛР2 на рушії Eucalyptus

Запуск з каталогу `Eucalyptus - Version 1.11/Full/Eucalyptus` (потрібна JRE 8 з `jjs`):

```
jjs -J-Dfile.encoding=UTF-8 -cp "eucalyptus.jar;lib/swingx.jar;lib/substance.jar;lib/substance-swingx.jar" <шлях>/sim/final.js -- <шлях>/sim
```

Результат (часові діаграми, T, S, E усіх конфігурацій) записується у `sim/final.md`.
