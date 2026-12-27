current attempts to add pinyin are successful
but I cannot add zero-width-spaces to the chinese.
This is because baldur's gate 2 does not have
an understanding of zws, and thus displays the □ utf-8
default box.

This means that although adding pinyin itself
is not so hard, adding mouse-over word-lookups is.
As in, its not just... add them, then do some
GUI manipulation.

We have options -

1. we can modify the engine to understand zws but not
print a character for them

2. we can do in-game nlp (urgh)

3. we can just release the pinyin version

## Generating the pinyin version

```bash
./setup_venv.sh
source ./activate_venv.sh
python main.py                # writes dialog_with_just_pinyin.tlk
python -m unittest test_main  # checks the rules below and the generated file
```

## Where the pinyin goes

- Names and other short labels: same line, `爱蒙 ai4 meng2`. The .tlk does not
  say which strings are names, so `is_name` in `main.py` goes by shape: at most
  16 characters, on one line, with no sentence punctuation.
- Everything else: on the line underneath.
- Strings with no Chinese in them are left alone. The engine uses some of them
  as data. Strrefs 103049-103058, 103145-103147 and 103195-103204 are the
  autosave and quicksave folder names (see
  [savename.2da](https://gibberlings3.github.io/iesdp/files/2da/2da_bgee/savename.htm)),
  and a newline is not allowed in a Windows folder name.
