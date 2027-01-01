# CSSM Mono

![CSSM](docs/logo.svg)

Моноширинний лого-шрифт із лігатурою **CSSM**: у першої «S» зрізано верхній термінал, у другої — нижній.

Заснований на **Noto Mono 1.00**. У репозиторії немає бінарних шрифтів: `build.py` завантажує оригінал, перевіряє його контрольну суму та генерує Regular і Bold.

## Завантаження

Готові TTF з’являються на вкладці **Releases**.

## Збірка

Потрібні Python 3.10+ та інтернет для першого запуску.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python build.py
```

Результат: `dist/CSSMMono-Regular.ttf` і `dist/CSSMMono-Bold.ttf`.

## Лігатура

| OpenType-фіча | Дія |
|---|---|
| `calt` (зазвичай увімкнена) | пара `SS` замінюється на дві зрізані «S» |
| `ss01` | кожна `S` зі зрізаним верхом |
| `ss02` | кожна `S` зі зрізаним низом |

`calt` спрацьовує на будь-яку пару великих `SS`, не лише всередині `CSSM`. Зрізані гліфи також доступні за кодами `U+E000` та `U+E001`.

```css
@font-face {
  font-family: "CSSM Mono";
  src: url("CSSMMono-Regular.ttf");
}

.logo {
  font-family: "CSSM Mono", monospace;
  font-variant-ligatures: contextual;
}
```

## Як це зроблено

- **Джерело:** [`NotoMono-Regular.ttf`](https://github.com/notofonts/noto-fonts/blob/8ef14e6c606a7a0ef3943b9ca01fd49445620d79/hinted/NotoMono-Regular.ttf) з репозиторію `notofonts/noto-fonts`, зафіксований за комітом і SHA-256.
- **Зрізи:** з контуру «S» віднімаються прямокутники (`CUTS` у `build.py`).
- **Bold:** Noto Mono не має жирного накреслення, тому Bold синтетичний — кожен контур розширено на 24 одиниці.
- **Хінтинг** видалено.

## Ліцензія

Шрифт і код збірки поширюються за [SIL Open Font License 1.1](OFL.txt).

Noto is a trademark of Google Inc. Проєкт не пов’язаний із Google чи Monotype і не схвалений ними.
