import re

import pinyiniser as pyer
from tlk_parser import Tlk

PUNCTUATION_REPLACEMENTS = dict[str, str](sorted({
  " 。 ": "。", " 。": "。", "。 ": "。",
  "， ": "，",
  " ，": "，",
  " ， ": "，",
  "： ": "：",
  " ：": "：",
  " ： ": "：",
  " : ": ":",
  " \\ n": "\\n", "\\ n": "\\n",
  " ！ ": "！", " ！": "！", "！ ": "！",
  " !": "!",
  " \\ ": "\\",
  " \"": "\"", "\" ": "\"",
  " ？": "？",
  "？ ": "？",
  " ？ ": "？",
  "> ": ">", " , ": ",",
  " — — ": "——", " -- > ": "-->",
  "* * * ": "***",
  "* ": "*", " *":"*", " * ": "*",
  "\u201c ": "\u201c", " \u201d": "\u201d",
  " \u201c": "\u201c", "\u201d ": "\u201d ",
  "… …": "……", "…… ": "……", " ……": "……",
  "（ ": "（", " ）": "）",
  "] ": "]", " [": "[",
  " ]": "]", "[ ": "[",
  ". . .": "...",
  " _ ": "_",
  "  -  ": "-",
  "- ": "-",
  "+ ": "+",
  " % ": "%",
  # Strip leading space after newlines in pinyin (caused by ' '.join on \n segments)
  "\n ": "\n",
  " / ": "/",
}.items(), key=lambda kv: len(kv[0]), reverse=True))

# Infinity Engine substitution tokens as they appear in dialogue strings.
GAME_TOKENS = {'<CHARNAME>', '<BROTHERSISTER>', '<DAYANDMONTH>',
  '<DAYNIGHT>', '<DAYNIGHTALL>', '<GABBER>', '<GAMEDAY>', '<GAMEDAYS>',
  '<GIRLBOY>', '<HESHE>', '<HIMHER>', '<HISHER>', '<LADYLORD>', '<LEVEL>',
  '<MALEFEMALE>', '<MANWOMAN>', '<MONTH>', '<MONTHNAME>', '<DAY>', '<PLAYER1-6>',
  '<PRO_BROTHERSISTER>', '<PRO_CLASS>', '<PRO_GIRLBOY>', '<PRO_HESHE>',
  '<PRO_HIMHER>', '<PRO_HISHER>', '<PRO_LADYLORD>', '<PRO_MALEFEMALE>',
  '<PRO_MANWOMAN>', '<PRO_MASTERMISTRESS>', '<PRO_RACE>', '<PRO_SIRMAAM>',
  '<PRO_SONDAUGHTER>', '<RACE>', '<SIRMAAM>', '<SONDAUGHTER>', '<TM>', '<YEAR>',
  '<SPELLLEVEL>', '<WEAPONNAME>', '<SPECIALABILITYNAME>', '<ITEMCOST>',
  '<ITEMNAME>', '<DURATION>', '<HOUR>', '<PRO>', '<PLAYER1>', '<PLAYER2>',
  '<PLAYER3>', '<PLAYER4>', '<PLAYER5>', '<PLAYER6>', '<DAMAGER>', '<DAMAGEE>',
  '<AMOUNT>', '<TYPE>', '<FIGHTERTYPE>', '<MAGESCHOOL>', '<RESISTED>',
  '<SERVERVERSION>', '<CLIENTVERSION>', '<MINIMUM>', '<MAXIMUM>', '<script>',
  '<CLASS>', '<CurrentChapter>', '<HP>', '<EXPERIENCE>', '<NEXTLEVEL>',
  '<number>', '<DURATIONNOAND>', '<DOTS1>', '<DOTS2>', '<DOTS3>', '<DOTS4>',
  '<DOTS5>', '<EXPERIENCEAMOUNT>', '<TARGET>', '<CREATURE>', '<LEVELDIF>',
  '<losing>', '<battle>', '<RESOURCE>', '<PRO_HEHER>', '<AREA_NAME>',
  '<MISSING_CONTENT>', '<PERCENT_COMPLETE>', '<TIME_REMAINING>',
  '<PRO_LORDLADY>', '<PRO_SIRMADAM>',
  # Misspelled in original .tlk
  '<PRO_BROTHERSiSTER>'
}

SPECIAL_TOKENS = GAME_TOKENS | pyer.special_tokens
REPLACEMENTS = PUNCTUATION_REPLACEMENTS

HAN = re.compile('[\u3400-\u9fff\uf900-\ufaff]')

# One issue we've had is that character names cause a graphical glitch if they
# span greater than 1 line (sometimes, I think it's to do with passage length).
# The glitch causes the first line of the speaking passage to be shunted to the
# left off screen, so you lose a few characters
# By trying to force 'names', which I've defined as short strings with only a
# few accepted pieces of punctuation (see “好伙伴”柏传德 and 威廉·加斯特 as
# examples of names with punctuation), to live on only one line, we have
# attempted to eliminate this problem
MAX_NAME_LENGTH = 16
NOT_A_NAME = re.compile(r'[\n\t。！？!?…，,；;、]|(?:[：:—～.]|－－)$')

d = pyer.get_dictionary()
def mapper(string: str) -> str:
  # Strings without Chinese have no pinyin to add, and the engine relies on some
  # of them verbatim: 103049 onwards are save folder names (see savename.2da),
  # and empty entries must stay empty.
  if not HAN.search(string):
    return string

  return add_pinyin(string, d)

def is_name(string: str) -> bool:
  return len(string) <= MAX_NAME_LENGTH and not NOT_A_NAME.search(string)

def add_pinyin(string: str, d):
  chinese, pinyin = pyer.get_segments_and_pinyin(string, d, SPECIAL_TOKENS)
  chinese = ''.join(chinese)
  pinyin = ' '.join(pinyin)
  if is_name(chinese):
    return chinese + ' ' + tidy_punctuation(pinyin)
  if (chinese.count('\n') > 1):
    return tidy_punctuation(chinese + '\n\n' + pinyin)
  return tidy_punctuation(chinese + '\n' + pinyin)

def tidy_punctuation(string: str) -> str:
  for old, new in REPLACEMENTS.items():
    string = string.replace(old, new)
  return string

def main(lang, encoding):
  print(f"Processing {lang} with encoding {encoding}")
  tlk = Tlk('materials/translations/dialog_zh.tlk', encoding)

  mapped_tlk = tlk.map_strings(mapper)

  for rep in mapped_tlk.string_reps:
    if '<MISSING_CONTENT>' in rep.str_string:
      print(rep.str_string)

  mapped_tlk.save_tlk('dialog_with_just_pinyin')

  return None

if __name__ == "__main__":
  main('chinese', 'utf_8')