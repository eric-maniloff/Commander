import argparse
import unittest
from unittest.mock import MagicMock

from keepercommander.commands.base import Command, normalize_leading_dash_option_values


class _SampleGatewayCommand(Command):
    def __init__(self):
        super().__init__()
        self.received_kwargs = None
        self._parser = argparse.ArgumentParser(prog='pam gateway remove')
        self._parser.add_argument('--gateway', '-g', required=True, dest='gateway', action='store')
        self._parser.add_argument('--tag', '-t', dest='tags', action='append')
        self._parser.add_argument('--force', '-f', dest='force', action='store_true')

    def get_parser(self):
        return self._parser

    def execute(self, params, **kwargs):
        self.received_kwargs = kwargs
        return kwargs


class TestLeadingDashUidArgs(unittest.TestCase):
    def setUp(self):
        self.params = MagicMock()
        self.params.environment_variables = {}

    def test_short_flag_with_leading_dash_uid(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '-g -g3DByO5TdOyNKtLOb2PnQ')
        self.assertEqual(res['gateway'], '-g3DByO5TdOyNKtLOb2PnQ')

    def test_short_flag_with_quoted_leading_dash_uid(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '-g "-zcqaoSmTtecbiCPFMM75Q"')
        self.assertEqual(res['gateway'], '-zcqaoSmTtecbiCPFMM75Q')

        cmd2 = _SampleGatewayCommand()
        res2 = cmd2.execute_args(self.params, "-g '-zcqaoSmTtecbiCPFMM75Q'")
        self.assertEqual(res2['gateway'], '-zcqaoSmTtecbiCPFMM75Q')

    def test_long_flag_with_leading_dash_uid(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '--gateway -zcqaoSmTtecbiCPFMM75Q')
        self.assertEqual(res['gateway'], '-zcqaoSmTtecbiCPFMM75Q')

    def test_double_leading_dash_uid(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '-g --cqaoSmTtecbiCPFMM75Q -f')
        self.assertEqual(res['gateway'], '--cqaoSmTtecbiCPFMM75Q')
        self.assertTrue(res['force'])

    def test_append_action_with_leading_dash_uid(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '-g -g3DByO5TdOyNKtLOb2PnQ -t -zcqaoSmTtecbiCPFMM75Q')
        self.assertEqual(res['gateway'], '-g3DByO5TdOyNKtLOb2PnQ')
        self.assertEqual(res['tags'], ['-zcqaoSmTtecbiCPFMM75Q'])

    def test_explicit_equals_syntax_unchanged(self):
        cmd = _SampleGatewayCommand()
        res = cmd.execute_args(self.params, '--gateway=-g3DByO5TdOyNKtLOb2PnQ')
        self.assertEqual(res['gateway'], '-g3DByO5TdOyNKtLOb2PnQ')

    def test_boolean_flag_not_joined_with_uid(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('-f', '--force', action='store_true')
        parser.add_argument('uid')
        tokens = ['-f', '-g3DByO5TdOyNKtLOb2PnQ']
        self.assertEqual(normalize_leading_dash_option_values(parser, tokens), tokens)

    def test_tokens_after_double_dash_untouched(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('-g', '--gateway', action='store')
        parser.add_argument('rest', nargs='*')
        tokens = ['--', '-g', '-g3DByO5TdOyNKtLOb2PnQ']
        self.assertEqual(normalize_leading_dash_option_values(parser, tokens), tokens)

    def test_non_uid_flag_not_rewritten(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('-g', '--gateway', action='store')
        tokens = ['-g', '--help']
        self.assertEqual(normalize_leading_dash_option_values(parser, tokens), tokens)


if __name__ == '__main__':
    unittest.main()
