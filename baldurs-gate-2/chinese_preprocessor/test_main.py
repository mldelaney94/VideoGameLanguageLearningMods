import re
import unittest
from pathlib import Path

from tlk_parser import Tlk

from main import mapper

HERE = Path(__file__).parent
AIMENG = (16453, 16454)
# Every SLOTNAME in BG2EE's savename.2da.
SAVE_FOLDERS = [*range(103049, 103059), *range(103145, 103148),
  *range(103195, 103205)]


class MapperTest(unittest.TestCase):
  def test_names_keep_pinyin_on_the_same_line(self):
    self.assertEqual(mapper('爱蒙'), '爱蒙ai4meng2')
    for name in ('“好伙伴”柏传德', '威廉·加斯特', '威廉·比尔·小威廉'):
      self.assertNotRegex(mapper(name), r'\s')

  def test_whitespace_around_a_name_is_trimmed(self):
    self.assertEqual(mapper(' “恶魔”菲德拉克'), '“恶魔”菲德拉克“e4mo2”fei1de2la1ke4')
    self.assertEqual(mapper('豺狼人队长\n').count('\n'), 0)

  def test_dialogue_keeps_pinyin_underneath(self):
    self.assertEqual(mapper('当然，爱蒙。'), '当然，爱蒙。\ndang1ran2，ai4 meng2。')

  def test_strings_without_chinese_are_untouched(self):
    for string in ('', '000000000-Auto-Save', '<CHARNAME>', 'TCP/IP',
                   '<NO TEXT>', '？？？'):
      self.assertEqual(mapper(string), string)

  def test_tokens_survive_in_the_pinyin(self):
    for token in ('<PRO_SIRMADAM>', '<PRO_LORDLADY>', '<PRO_BROTHERSiSTER>',
                  '<PERCENT_COMPLETE>', '<TIME_REMAINING>'):
      self.assertEqual(mapper(f'你好，{token}。').count(token), 2)


class GeneratedTlkTest(unittest.TestCase):
  @classmethod
  def setUpClass(cls):
    cls.source = Tlk(HERE / 'materials/translations/dialog_zh.tlk')
    cls.output = Tlk(HERE / 'dialog_with_just_pinyin.tlk')

  def test_aimeng(self):
    for strref in AIMENG:
      self.assertEqual(
        self.output.string_reps[strref].str_string, '爱蒙ai4meng2')

  def test_save_folder_names_are_untouched(self):
    for strref in SAVE_FOLDERS:
      name = self.source.string_reps[strref].str_string
      self.assertRegex(name, r'^\d{9}-')
      self.assertEqual(self.output.string_reps[strref].str_string, name)

  def test_empty_entries_stay_empty(self):
    for source, output in zip(
        self.source.string_refs, self.output.string_refs, strict=True):
      self.assertEqual(source.i_str_len == 0, output.i_str_len == 0)

  def test_every_token_is_intact(self):
    token = re.compile(r'<[A-Za-z_0-9]+>')
    for source, output in zip(
        self.source.string_reps, self.output.string_reps, strict=True):
      expected = token.findall(source.str_string)
      if output.str_string != source.str_string:
        expected *= 2
      self.assertEqual(token.findall(output.str_string), expected)


if __name__ == '__main__':
  unittest.main()
