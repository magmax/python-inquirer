import unittest
from unittest.mock import MagicMock

import inquirer.errors as errors
import inquirer.questions as questions
import tests.integration.console_render.helper as helper
from inquirer.render import ConsoleRender


class BasicTest(unittest.TestCase, helper.BaseTestCase):
    def setUp(self):
        self.base_setup()

    def tearDown(self):
        self.base_teardown()

    def test_rendering_erroneous_type(self):
        question = questions.Question("foo", "bar")

        sut = ConsoleRender()
        with self.assertRaises(errors.UnknownQuestionTypeError):
            sut.render(question)

    def test_height_uses_terminal_height(self):
        sut = ConsoleRender()
        sut.terminal = MagicMock(width=120, height=40)

        self.assertEqual(sut.width, 120)
        self.assertEqual(sut.height, 40)

    def test_height_defaults_to_24_when_terminal_height_is_none(self):
        sut = ConsoleRender()
        sut.terminal = MagicMock(width=120, height=None)

        self.assertEqual(sut.height, 24)

    def test_render_in_bottombar_uses_terminal_height(self):
        sut = ConsoleRender()
        sut.terminal = MagicMock(width=120, height=40)
        sut.terminal.clear_eos.return_value = ""

        sut.render_in_bottombar("meuh")

        sut.terminal.location.assert_called_once_with(0, 38)
        self.assertInStdout("meuh")
