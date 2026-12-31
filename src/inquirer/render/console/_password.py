from inquirer.render.console._text import Text


class Password(Text):
    def get_value_parts(self):
        before, after = super().get_value_parts()
        return self.question.echo * len(before), self.question.echo * len(after)

    def handle_validation_error(self, error):
        if error.reason:
            return error.reason

        return f"Entered value is not a valid {self.question.name}."
