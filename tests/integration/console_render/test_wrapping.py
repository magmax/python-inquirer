import unittest

from blessed import Terminal
from readchar import key

import inquirer.questions as questions
import tests.integration.console_render.helper as helper
from inquirer.render import ConsoleRender


class NarrowTerminal(Terminal):
    width = 12
    move_up = "<up>"
    move_down = "<down>"
    move_left = "<left>"

    def clear_eos(self):
        return "<clear>"

    def move_x(self, column):
        return f"<col {column}>"


class WrappingTest(unittest.TestCase, helper.BaseTestCase):
    def setUp(self):
        self.base_setup()

    def tearDown(self):
        self.base_teardown()

    def render(self, question, *keys):
        console = ConsoleRender(event_generator=helper.event_factory(*keys, key.ENTER))
        console.terminal = NarrowTerminal()
        return console.render(question)

    def test_erase_wrapped_input_when_it_shrinks_back_to_one_line(self):
        result = self.render(questions.Text("name", "Name"), *"abc", key.BACKSPACE, "d")

        self.assertEqual("abd", result)
        # "[?] Name: ab" fills the row. Only the next character causes a wrap.
        self.assertNotInStdout("Name: ab\r<up>")
        self.assertInStdout("Name: abc\r<up>\r<clear>")
        self.assertInStdout("Name: abd\n")

    def test_edit_and_submit_from_an_earlier_row(self):
        result = self.render(questions.Text("name", "Name"), *"abc", key.LEFT, key.LEFT, "X", key.LEFT)

        self.assertEqual("aXbc", result)
        self.assertInStdout("Name: abc<col 0>")
        self.assertInStdout("Name: abc<up><col 11>")
        self.assertInStdout("Name: aXbc<up><col 11><down>\n")

    def test_multiple_wraps_count_display_cells_and_the_visible_default(self):
        question = questions.Text("name", "Name", default="界界abc", show_default=True)
        self.assertEqual("界界abc!", self.render(question, "!"))
        self.assertInStdout("Name (界界abc): 界界abc\r<up><up>\r<clear>")

    def test_wide_character_cannot_fit_in_the_last_column(self):
        value = "a界" + "b" * 11
        self.assertEqual(value, self.render(questions.Text("name", "Name", default=value), key.LEFT))
        self.assertInStdout(f"Name: {value}\r<up><up>\r<clear>")

    def test_use_masked_width_when_editing_a_password(self):
        question = questions.Password("password", message="Name", echo="*")
        self.assertEqual("界ab", self.render(question, *"界ab", key.LEFT, key.LEFT))
        self.assertNotInStdout("界")
        self.assertNotInStdout("Name: **\r<up>")
        self.assertInStdout("Name: ***<up><col 11><down>\n")

    def test_password_current_value_still_includes_cursor_movement(self):
        renderer = ConsoleRender().render_factory("password")
        password = renderer(questions.Password("password", default="abc"), terminal=NarrowTerminal())
        password.process_input(key.LEFT)
        self.assertEqual("***<left>", password.get_current_value())
