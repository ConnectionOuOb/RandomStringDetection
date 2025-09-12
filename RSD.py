from transformers import AutoTokenizer


class RandomStringUrlDetection:
    """
    Random String Detection

    Args:
    ---
    rate_most: float = 0.9
        The most ratio of random string
    seperators: list[str] = [".", "-"]
    tokenizer: AutoTokenizer
    """

    rate_most: float = 0.9
    seperators: list[str] = [".", "-"]
    tokenizer: AutoTokenizer

    def __init__(
        self,
        model: str = "google/gemma-3-1b-it",
    ) -> None:
        self.tokenizer = AutoTokenizer.from_pretrained(model)
        return None

    def dynamic_cutoff(self, str_len: int, num_const: float = 0.5) -> float:
        """
        Dynamic adjust cutoff

        Args:
        ---
        str_len: int
        num_const: float = 0.50
            Strict mode: 0.50
            Lenient mode: 0.37
        ---

        Formula:
            cutoff = num_const + 1.5 / str_len
        Condition function:
            f(x)=If(x>3, num_const+((1.5)/(x)))
        """
        return num_const + 1.5 / str_len

    def get_parts(self, url: str) -> list[str]:
        """
        Split the string into parts
        """
        for sep in self.seperators:
            url = url.replace(sep, " ")
        return url.split(" ")

    def tokenize_parts(self, parts: list[str]) -> list[int]:
        """
        Tokenize the parts
        """
        tensors = self.tokenizer(parts, return_tensors="pt", padding=True)

        non_zero = []
        for t in tensors.input_ids.tolist():
            non_zero.append([c for c in t if c > 0])

        return non_zero

    def str_stats(self, target: str) -> list[float]:
        len_target = len(target)

        if len_target == 0:
            return [0.0, 0.0]

        num_digit = len([c for c in target if c.isdigit()])

        return [len_target, num_digit / len_target]

    def is_random(
        self,
        tensor: list[int],
        lens: list[list[float]],
    ) -> bool:
        """
        Determine if the string is random

        The criteria for determining if the string is random:
        1. All digits
        2. Token ratio is greater than cutoff_strict
        3. The length of the two consecutive parts is less than 4 and all digits
        4. The length of the two consecutive parts is less than 4 and the token ratio is too high
        """

        prev_all_digit = False
        prev_over_lenient = False

        history = []

        for i, t in enumerate(tensor):
            strlen = lens[i][0]
            if strlen == 0:
                continue

            rate_digit = lens[i][1]
            rate_token = len(t) / strlen
            cutoff_strict = self.dynamic_cutoff(strlen)
            cutoff_lenient = self.dynamic_cutoff(strlen, 0.37)

            all_alpha = rate_digit == 0.0
            all_digit = rate_digit == 1.0
            over_lenient = rate_token > cutoff_lenient
            history.append((strlen, all_alpha, all_digit))

            if strlen > 4:
                # All digits
                if all_digit:
                    return True

                # Token ratio is greater than cutoff_dynamic
                if rate_token > cutoff_strict:
                    return True
            else:
                # The length of the two consecutive parts is less than 4 and all digits
                if prev_all_digit and all_digit:
                    return True

                # The length of the two consecutive parts is less than 4 and the token ratio is too high
                if prev_over_lenient and over_lenient:
                    return True

            # Special case, character-digit-character, e.g. `372-aad-485.mktoutil.com`
            if len(history) > 2:
                if history[-3][2] and history[-2][1] and history[-1][2]:
                    return True

            prev_all_digit = all_digit
            prev_over_lenient = over_lenient

        return False

    def determine_url(self, url: str) -> bool:
        """
        Determine if the string is random
        """

        parts = self.get_parts(url)

        # Do not process too short strings, because it is easy to misjudge
        if len(parts) < 3:
            return False

        # Tokenize the parts
        tensors = self.tokenize_parts(parts)
        if not tensors:
            return False

        return self.is_random(
            tensors,
            [self.str_stats(p) for p in parts],
        )


def main():
    target_strings: list[str] = [
        "abc123.456.com",
        "sdajshdkahsdkajshdakjsd.123.com",
        "LoveAndPeace.nctu.com",
        "12304-56454.nycu.com",
        "HelloWorld.program.com",
        "RandomString.Generator.top",
        "sd13-2sd2a13sd.com",
    ]

    rsd_tool = RandomStringUrlDetection()

    for target_string in target_strings:
        print(target_string, rsd_tool.determine_url(target_string))


if __name__ == "__main__":
    main()
